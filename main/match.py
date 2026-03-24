import math
import numpy as np
import mysql.connector
from typing import Sequence, List, Tuple, Dict, Any
from openai import OpenAI
from sklearn.metrics.pairwise import cosine_similarity as skl_cosine_similarity 
from datetime import datetime, timedelta

# --- 설정 및 상수 ---
# ✅ OpenAI 클라이언트 설정 (여기에 실제 키를 넣어주세요)
client = OpenAI(api_key="") 

# MySQL DB 연결 설정
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "!", # 비밀번호 수정 필요
    "database": "test"
}

# 매칭 상수 설정
D_MAX: float = 1000.0  # 최대 거리 (m)
T_MAX: float = 15.0    # 최대 시간 차이 (분)

# 가중치 설정 (거리, 시간, 선호도)
W_DIST: float = 0.2
W_TIME: float = 0.2
W_PREF: float = 0.6

# 벡터 차원 및 바이트 크기
EMB_DIM = 1536
EMB_BYTE_SIZE = EMB_DIM * 4

# 건물 사이의 거리 정보 (m) - 양방향 키 포함
BUILDING_DISTANCES: Dict[Tuple[str, str], float] = {
    # 겹치는 키
    ("정문", "정문"): 0.0, ("백록관", "백록관"): 0.0,
    ("중앙도서관", "중앙도서관"): 0.0, ("미래도서관", "미래도서관"): 0.0,
    ("동문", "동문"): 0.0, ("후문", "후문"): 0.0,   

    # 정방향
    ("정문", "백록관"): 290.0, ("정문", "중앙도서관"): 720.0,
    ("정문", "미래도서관"): 900.0, ("정문", "동문"): 990.0,
    ("정문", "후문"): 840.0, ("백록관", "중앙도서관"): 430.0,
    ("백록관", "미래도서관"): 750.0, ("백록관", "동문"): 830.0,
    ("백록관", "후문"): 550.0, ("중앙도서관", "미래도서관"): 660.0,
    ("중앙도서관", "동문"): 720.0, ("중앙도서관", "후문"): 180.0,
    ("미래도서관", "동문"): 80.0, ("미래도서관", "후문"): 820.0,
    ("동문", "후문"): 870.0,

    # 역방향
    ("백록관", "정문"): 290.0, ("중앙도서관", "정문"): 720.0,
    ("미래도서관", "정문"): 900.0, ("동문", "정문"): 990.0,
    ("후문", "정문"): 840.0, ("중앙도서관", "백록관"): 430.0,
    ("미래도서관", "백록관"): 750.0, ("동문", "백록관"): 830.0,
    ("후문", "백록관"): 550.0, ("미래도서관", "중앙도서관"): 660.0,
    ("동문", "중앙도서관"): 720.0, ("후문", "중앙도서관"): 180.0,
    ("동문", "미래도서관"): 80.0, ("후문", "미래도서관"): 820.0,
    ("후문", "동문"): 870.0,
}

# --- 헬퍼 함수 ---

def get_pref_embedding(text: str) -> List[float]:
    """선호 텍스트를 임베딩 벡터로 변환"""
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text,
    )
    return response.data[0].embedding

def cosine_similarity(a: Sequence[float], b: Sequence[float]) -> float:
    """코사인 유사도 계산"""
    vec_a = np.array(a).reshape(1, -1)
    vec_b = np.array(b).reshape(1, -1)
    return skl_cosine_similarity(vec_a, vec_b)[0][0]

def get_building_distance(start: str, end: str) -> float:
    """건물 거리 조회"""
    key = (start, end)
    distance = BUILDING_DISTANCES.get(key)
    # 거리를 못 찾으면 최대 페널티 부여
    return distance if distance is not None else D_MAX + 10.0

def calc_components(
    distance_m: float, delta_min: float, emb_a: Sequence[float], emb_b: Sequence[float],
    D_max: float = D_MAX, T_max: float = T_MAX,
) -> Tuple[float, float, float]:
    """각 항목별 점수(0.0 ~ 1.0) 계산"""
    S_dist = max(0.0, 1.0 - distance_m / D_max)
    S_time = max(0.0, 1.0 - delta_min / T_max)
    cos = cosine_similarity(emb_a, emb_b)
    S_pref = (cos + 1.0) / 2.0  
    return S_dist, S_time, S_pref

def match_score(
    distance_m: float, delta_min: float, emb_a: Sequence[float], emb_b: Sequence[float],
    w_dist: float = W_DIST, w_time: float = W_TIME, w_pref: float = W_PREF,
) -> Tuple[float, float, float, float]:
    """최종 점수 계산"""
    S_dist, S_time, S_pref = calc_components(distance_m, delta_min, emb_a, emb_b)
    score = w_dist * S_dist + w_time * S_time + w_pref * S_pref
    return S_dist, S_time, S_pref, score

# --- DB 로드 함수 ---
def load_candidates_and_deserialize_embeddings(user_time_str: str) -> List[Dict[str, Any]]:
    """DB에서 시간 조건(T_MAX)에 맞는 후보자를 불러오고 벡터 역직렬화"""
    candidates = []
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=True)

        sql = f"""
        SELECT username, arr, dest, timetable, pref, ev
        FROM campusta3
        WHERE triptype = '등교'
        AND ABS(TIME_TO_SEC(TIMEDIFF(timetable, %s)) / 60) <= %s;
        """
        cursor.execute(sql, (user_time_str, T_MAX))
        
        for row in cursor.fetchall():
            binary_vector = row['ev']
            if binary_vector and len(binary_vector) == EMB_BYTE_SIZE:
                retrieved_vector = np.frombuffer(binary_vector, dtype=np.float32)
                row['embedding'] = retrieved_vector.tolist() 
                candidates.append(row)

    except Exception as e:
        print(f"🚨 DB 로드 중 오류: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()
    
    return candidates

# --- [핵심 수정] 랭킹 매칭 로직 ---
def find_ranked_matches_for_user(user_info: Dict[str, Any], top_n: int = 50) -> None:
    """
    유저 정보를 기반으로 후보자들의 점수를 매기고, 상위 N명을 출력합니다.
    """
    user_name = user_info.get('username', 'Unknown')
    
    print("\n" + "="*60)
    print(f"📋 [매칭 리포트] 사용자: {user_name}")
    print(f"📍 경로: {user_info['arr']} → {user_info['dest']}")
    print(f"⏰ 시간: {user_info['time']}")
    print(f"📝 선호: {user_info['pref_text']}")
    print("="*60 + "\n")

    # 1. 사용자 A 임베딩
    emb_A = get_pref_embedding(user_info['pref_text'])
    
    # 2. DB 후보자 로드 (시간 조건 만족하는 사람만)
    candidates = load_candidates_and_deserialize_embeddings(user_info['time'])
    
    if not candidates:
        print("🚨 조건(시간 15분 이내)에 맞는 후보자가 DB에 없습니다.")
        return

    print(f"🔍 1차 필터링(시간 조건) 통과 후보자: {len(candidates)}명\n")

    # 3. 모든 후보자 점수 계산 및 리스트 저장
    scored_candidates = []

    for cand in candidates:
        # 거리 계산 (User Dest <-> Cand Dest)
        distance_m = get_building_distance(user_info['dest'], cand['dest'])
        
        # 시간 차이 계산
        time_a = datetime.strptime(user_info['time'], "%H:%M:%S")
        time_b = datetime.strptime(str(cand['timetable']), "%H:%M:%S")
        delta_min = abs((time_a - time_b).total_seconds()) / 60.0
        
        # 점수 산출
        S_dist, S_time, S_pref, score = match_score(
            distance_m=distance_m,
            delta_min=delta_min,
            emb_a=emb_A,
            emb_b=cand['embedding']
        )
        
        # 결과 저장
        cand_result = {
            "name": cand['username'],
            "dest": cand['dest'],
            "pref_text": cand['pref'],
            "time": cand['timetable'],
            "score": score,
            "dist_m": distance_m,
            "delta_min": delta_min,
            "s_pref": S_pref,
            "s_dist": S_dist,
            "s_time": S_time
        }
        scored_candidates.append(cand_result)

    # 4. 점수 기준 내림차순 정렬 (높은 점수가 1등)
    scored_candidates.sort(key=lambda x: x['score'], reverse=True)

    # 5. 상위 N명(또는 전체) 출력
    display_count = min(len(scored_candidates), top_n)
    
    print(f"🏆 상위 {display_count}명 매칭 결과 (총점 순)\n")
    print(f"{'순위':<4} | {'이름':<6} | {'총점':<6} | {'목적지':<6} | {'시간차':<5} | {'선호유사도':<6} | {'상대방 선호 텍스트'}")
    print("-" * 110)

    for rank, cand in enumerate(scored_candidates[:display_count], start=1):
        print(
            f"{rank:<4} | "
            f"{cand['name']:<6} | "
            f"{cand['score']:.4f} | "
            f"{cand['dest']:<6} | "
            f"{cand['delta_min']:.1f}분  | "
            f"{cand['s_pref']:.4f}   | "
            f"{cand['pref_text'][:30]}..." # 텍스트 너무 길면 자름
        )
    
    print("-" * 110)
    
    # 1등 상세 정보 별도 출력
    top_one = scored_candidates[0]
    print(f"\n🥇 [최종 추천 1위]: {top_one['name']}")
    print(f"   - 목적지 거리: {top_one['dist_m']}m (점수: {top_one['s_dist']:.2f})")
    print(f"   - 시간 차이  : {top_one['delta_min']}분 (점수: {top_one['s_time']:.2f})")
    print(f"   - 성향 일치도: {top_one['s_pref']:.4f}")
    print(f"   - 전체 텍스트: {top_one['pref_text']}")


# --- 실행부 ---
if __name__ == "__main__":
    
    # 사용자 A 정보 설정
    user_A = {
        "username": "A", 
        "triptype": "등교",
        "arr": "남춘천역",
        # 🚨 [수정] dest는 거리 계산을 위해 반드시 '건물 이름'이어야 합니다.
        # 기존 "혼성,조용..."은 pref_text에만 남기고, 여기는 실제 도착지(예: 미래도서관)를 넣어야 합니다.
        "dest": "미래도서관", 
        "time": "10:00:00",
        "pref_text": "여자, 수다. 비흡연자"
    }

    if 'username' in user_A:
        # 상위 50명까지 출력 요청
        #find_ranked_matches_for_user(user_A, top_n=50)
        emb_A = get_pref_embedding(user_A["pref_text"])
        print(emb_A)
    else:
        print("🚨 오류: 사용자 정보가 부족합니다.")