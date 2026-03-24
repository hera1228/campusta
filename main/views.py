from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from .matching_service import create_or_join_match
from .models import Timetable

@csrf_exempt
@require_POST
def match_request_view(request):
    try:
        dep_arr_flag = int(request.POST['dep_arr_flag'])  # 0: 등교, 1: 하교
        time_id = int(request.POST['time_id'])
        dep_ids = [int(x) for x in request.POST.getlist('dep_ids[]')]
        arr_ids = [int(x) for x in request.POST.getlist('arr_ids[]')]

        timetable = Timetable.objects.get(
            timetable_id=time_id,
            dep_arr_flag=dep_arr_flag
        )

    except (KeyError, ValueError, Timetable.DoesNotExist):
        return HttpResponseBadRequest("잘못된 파라미터")

    # 기존 로직과 동일하게 전달
    match = create_or_join_match(
        user_id=1,
        timetable_id=timetable.timetable_id,
        dep_ids=dep_ids,
        arr_ids=arr_ids
    )

    return JsonResponse({
        "match_id": match.match_id,
        "headcount": match.headcount,
        "status": match.match_status,
        "dep_arr_flag": dep_arr_flag,
        "time_id": time_id,
        "dep_ids": dep_ids,
        "arr_ids": arr_ids
    })

