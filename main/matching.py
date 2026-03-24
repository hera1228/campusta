from django.db import transaction
from django.db.models import F
from django.http import JsonResponse

from .models import (Matching, MatchMember, LocationMatch,
                     Timetable, Usert, Location)
import json
MAX_HEADCOUNT = 4


def _overlap(request):
    data = json.loads(request.body.decode('utf-8'))
    if request.method == 'GET':
        print('test')
        qs = data.get('qs', [])
        ids = data.get('ids', [])
        print(bool(set(qs) & set(ids)))

    return JsonResponse({'data': 1})


@transaction.atomic
def create_or_join_match(user_id: int,
                         timetable_id: int,
                         dep_ids: list[int],
                         arr_ids: list[int]) -> Matching:
    """
    단계 1~5B: 기존 방 있으면 합류, 없으면 새 방 개설.
    ChatRoom 등은 아직 만들지 않는다.
    """
    user      = Usert.objects.select_for_update().get(pk=user_id)
    timetable = Timetable.objects.get(pk=timetable_id)

    # 4) 후보 방 찾기
    cand_qs = (Matching.objects
               .select_for_update()
               .filter(match_status=0,
                       timetable=timetable,
                       headcount__lt=MAX_HEADCOUNT)
               .order_by('match_created_at'))

    for cand in cand_qs:
        dep_in_cand = list(LocationMatch.objects
                           .filter(match=cand,
                                   loc__loc_category__loc_category='DEP')
                           .values_list('loc_id', flat=True))
        arr_in_cand = list(LocationMatch.objects
                           .filter(match=cand,
                                   loc__loc_category__loc_category='ARR')
                           .values_list('loc_id', flat=True))

        if _overlap(dep_in_cand, dep_ids) and _overlap(arr_in_cand, arr_ids):
            # 5A) 기존 방 합류
            cand.headcount = F('headcount') + 1
            cand.save(update_fields=['headcount'])
            MatchMember.objects.create(match=cand, user=user)
            return cand

    # 5B) 새 방 개설
    new_match = Matching.objects.create(
        headcount=1,
        timetable=timetable,
        user=user,
    )

    # 출발지/도착지 모두 삽입
    loc_objs = list(Location.objects.filter(pk__in=dep_ids + arr_ids))
    LocationMatch.objects.bulk_create(
        [LocationMatch(match=new_match, loc=loc) for loc in loc_objs]
    )
    MatchMember.objects.create(match=new_match, user=user)
    return new_match