# 🚕 사용자 상황 정보 임베딩 기반 택시 동승 매칭

> 사용자 조건과 선호도를 반영한 사용자 매칭 서비스 백엔드입니다.  
> 임베딩 기반 유사도 계산과 수치 조건 비교를 결합해 매칭 정확도와 응답 속도를 개선했습니다.

---

## 📝 프로젝트 개요

- **프로젝트명**: 사용자 상황 정보 임베딩 기반 택시 동승 매칭
- **진행 기간**: 2025.03 ~ 2025.06
- **참여 인원**: 4명
> |                    Name                    |  Position   |
> | :----------------------------------------: | :---------: |
> | [김찬희](https://github.com/kmchnh) |    Back     |
> | [나예은](https://github.com/hera1228) |    Back     |
- **담당 역할**: 백엔드 개발, DB 설계, 매칭 로직 구현, 채팅 구현, API 개발
- **프로젝트 목적**: 사용자 입력 정보를 바탕으로 조건에 맞는 상대를 효율적으로 추천하고, 실시간 채팅까지 가능한 서비스를 구현하는 것

---

## 🛠 기술 스택

- Python
- Django Framework
- MySQL
- Redis
- Linux
- Git / GitHub
- Postman
- Notion

---

## 📊 시스템 아키텍처

![architecture](./images/architecture.png)

### 구성 설명
- 클라이언트 요청을 Django 서버에서 처리하고, REST API를 통해 데이터 통신을 수행했습니다.
- 사용자, 매칭, 채팅 관련 데이터는 MySQL에 저장했습니다.
- 실시간 채팅 기능은 Redis를 활용해 메시지 처리 구조를 구성했습니다.
- 카카오 로그인 API를 연동해 소셜 로그인 기능을 구현했습니다.

---

## 🔍 주요 기능

### 1. 회원가입 및 로그인
- 카카오 로그인 API 연동
- 세션 기반 사용자 인증 처리

### 2. 사용자 매칭 기능 💫💫💫
- 사용자 선호 문장을 임베딩 벡터로 변환해 DB에 저장
- 사용자 간 선호도는 코사인 유사도로 비교
- 거리 및 시간 차이는 효용 점수로 정량화
- 각 요소를 가중합하여 최종 매칭 점수 계산

![score](./images/score.png)

### 3. 실시간 채팅
- 매칭 성사 후 사용자 간 채팅 기능 제공
- LLM 기반 채팅 요약 기능 제공
- Redis 기반 메시지 처리 구조 구성

### 4. 사용자 정보 관리
- 사용자 프로필 조회 및 수정 API 개발
- 매칭 이력 및 채팅방 관련 데이터 조회 기능 구현

---

## 📊 DB 설계

![erd](./images/erd.png)

### 주요 테이블
- **User**: 회원 기본 정보 저장
- **MatchMember**: 사용자 선호 조건 저장
- **Matching**: 매칭 대기열 저장
- **ChatRoom**: 채팅방 정보 저장
- **ChatJoined**: 다대다 관계를 관리하는 매핑 테이블

### 설계 포인트
- 채팅방과 메시지 테이블을 분리해 실시간 기능과 저장 구조를 명확히 구성했습니다.
- 조회가 많은 컬럼은 인덱스를 고려해 검색 성능을 개선했습니다.
- 사용자-채팅방 다대다 관계는 조인 테이블(chat_joined)로 분리해 확장성과 데이터 정합성을 높였습니다.

---
## 📜 API List

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/match/create_preference_embedding/` | 사용자 선호 문장을 임베딩 벡터로 변환 |
| POST | `/match/calculate_preference_similarity/` | 두 임베딩 간 유사도 계산 |
| POST | `/match/request_matching/` | 최종 매칭 점수 계산 |
| POST | `/chat/room/create/` | 채팅방 생성 |
| GET | `/chat/history/` | 채팅 내역 조회 |
| POST | `/chat/getSummary/` | 채팅 내용 요약 |

### 예시 1. 선호 임베딩 생성 API

사용자가 입력한 선호 문장을 OpenAI Embedding으로 변환하여 벡터 형태로 반환합니다.  
생성된 벡터는 이후 선호도 비교 및 매칭 점수 계산에 활용했습니다.

#### Request / Response
```json
POST /match/create_preference_embedding/
{
  "preference_text": "조용한 분위기에서 대화하는 것을 좋아해요"
}

{
  "preference_text": "조용한 분위기에서 대화하는 것을 좋아해요",
  "embedding": [0.03424072265625, -0.01548004150390625, -0.0094757080078125, ...]
}
```

### 예시 2. 채팅 요약 API

채팅방 대화 내용을 바탕으로 약속 장소, 시간, 비용 정보를 추출합니다.

#### Request / Response
```json
POST /chat/getSummary/
{
  "user_id": 1,
  "room_id": 12
}

{
  "place": "강남역 1번 출구",
  "time": "19:00",
  "cost": "8000원"
}
```

---

## 🏷 기술적 선택

### 1. 클라우드 선택
- AWS, Naver Cloud, Google Cloud 중 어떤 서버를 사용할지 논의했습니다.
- 처음에는 AWS를 검토했지만, 설정 복잡도가 높고 소규모 팀 프로젝트에서 비용 부담이 커질 수 있다고 판단했습니다.
- Google Cloud는 초기 크레딧 제공으로 소규모 프로젝트에서 활용하기 적합하다고 판단해 선택했습니다.

### 2. 캐싱 대신 사전 계산 방식을 선택한 이유
- 매칭 요청 시마다 선호 텍스트를 실시간으로 임베딩하면 응답 시간이 길어질 수 있다고 판단했습니다.  
- 그래서 사용자 입력 시점에 선호 텍스트를 벡터로 변환해 DB에 저장하고, 매칭 시에는 저장된 벡터끼리 비교하는 구조를 사용했습니다.  
- 이를 통해 API 응답 속도를 개선하고, 불필요한 외부 호출을 최소화했습니다.

### 3. Redis를 도입한 이유
- 실시간 채팅 기능에서는 메시지의 빠른 전달과 동시 접속 상황에서의 안정적인 동작이 중요했습니다.
- Redis는 인메모리 기반으로 동작해 데이터 처리 속도가 빠르므로, 채팅 메시지와 같은 빈번한 이벤트를 즉시 처리하는 데 적합했습니다.
- 채팅 과정에서 발생하는 일시적인 데이터나 이벤트 처리를 DB와 분리함으로써, 불필요한 DB 부하를 줄이고 전체 서비스 효율을 높였습니다.

---

## 🧑‍🔧 트러블슈팅

### 1. 매칭 응답 지연 문제

#### 문제
초기 매칭 로직에서는 사용자 간 매칭 가능 여부 판단 자체를 외부 API 호출에 의존했습니다.  
사용자 선호 조건을 비교하고 매칭 가능 여부를 확인하는 과정을 API에게 직접 맡기다 보니, 요청 1회당 응답 시간이 길어지는 문제가 발생했습니다.

#### 원인
기존 방식은 매칭 요청이 들어올 때마다 사용자 조건을 API에 전달해 **"이 두 사용자가 매칭 가능한지"**를 직접 판단하도록 구성되어 있었습니다.

- 사용자 선호 텍스트 비교를 매번 API 호출로 처리
- 후보 사용자가 많아질수록 호출 횟수와 응답 대기 시간이 함께 증가
- 매칭 로직의 핵심 판단이 외부 응답 속도와 형식에 영향을 받음

이 방식은 자연어 비교에는 유리할 수 있었지만, 실시간 매칭 서비스에는 속도와 비용 측면에서 비효율적이었습니다.

#### 수정 전 코드
```python
response = client.responses.create(
    model="gpt-4.1-mini",
    input=f"""
    사용자 A 선호: {user_a_preference}
    사용자 B 선호: {user_b_preference}
    두 사용자가 동승 매칭에 적합한지 판단하고 JSON으로 반환해줘.
    """
)
```

#### 해결
매칭 판단 방식을 API 기반 비교에서 **임베딩 벡터 기반 유사도 계산 방식**으로 변경했습니다.

- 사용자 입력 시 선호 텍스트를 임베딩 벡터로 미리 저장
- 매칭 시에는 저장된 벡터끼리 비교
- 거리, 시간 조건은 별도 계산 로직으로 분리

#### 수정 후 코드
```python
embedding_a = client.embeddings.create(
    model="text-embedding-3-small",
    input=user_a_preference
)

embedding_b = client.embeddings.create(
    model="text-embedding-3-small",
    input=user_b_preference
)

similarity = cosine_similarity(
    [user_a_vector],
    [user_b_vector]
)[0][0]
```

#### 결과
- 불필요한 외부 호출을 줄여 응답 속도를 개선
- 매칭 로직 구조를 단순화해 유지보수성을 높임

---

### 2. 채팅 요약 응답 구조 불안정 문제

#### 문제
채팅방 대화에서 약속 장소, 시간, 비용을 추출하는 `getSummary` API를 구현하는 과정에서, LLM 응답 형식이 일정하지 않아 후처리 중 파싱 오류가 발생했습니다.

#### 원인
초기에는 외부 API 응답이 항상 `place`, `time`, `cost` 필드를 포함한 JSON 형식일 것이라고 가정하고 바로 파싱했습니다.  
그러나 실제로는 아래와 같은 문제가 발생할 수 있었습니다.

- JSON 앞에 설명 문장이 붙는 경우
- `"cost"` 대신 `"price"`처럼 필드명이 달라지는 경우
- 특정 항목이 비어 있거나 누락되는 경우

#### 수정 전 코드
```python
completion = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ],
)

ai_response = completion.choices[0].message.content
summary_data = json.loads(ai_response)  # 응답이 항상 올바른 JSON이라고 가정
return JsonResponse(summary_data)
```

#### 해결
처음에는 JSON 모드(response_format={"type": "json_object"})를 적용했지만, JSON 모드는 응답이 JSON 형식인지만 보장해 필드명이 바뀌거나 누락된 응답은 막지 못했습니다. 이후 응답 형식을 스키마로 강제하고 검증 로직을 추가하는 방식으로 개선했습니다.

1. **Structured Outputs(JSON Schema, strict)**로 place, time, cost 세 필드와 값의 타입(문자열 또는 null)을 API 수준에서 강제했습니다.
2. 대화에 정보가 없으면 값을 지어내지 않도록 null을 허용했습니다.
3. 파싱 실패와 필수 필드 누락을 검증하고, 실패하면 1회 재요청합니다.
4. 최종 실패 시에도 동일한 구조(null 값)로 반환해 화면 오류를 막고, 실패 건은 로그로 남깁니다.

```python
SUMMARY_KEYS = ("place", "time", "cost")

# place/time/cost 세 필드만 허용, 값은 문자열 또는 null
SUMMARY_SCHEMA = {
    "name": "chat_summary",
    "strict": True,
    "schema": {
        "type": "object",
        "properties": {key: {"type": ["string", "null"]} for key in SUMMARY_KEYS},
        "required": list(SUMMARY_KEYS),
        "additionalProperties": False,
    },
}


def summarize_chat(chat_history_str, max_retries=1):
    """대화에서 장소, 시간, 비용을 추출한다. 검증 실패 시 재요청하고, 최종 실패 시 None을 반환한다."""
    for attempt in range(1, max_retries + 2):
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_schema", "json_schema": SUMMARY_SCHEMA},
        )
        ai_response = completion.choices[0].message.content

        # 1) JSON 파싱 검증
        try:
            summary = json.loads(ai_response)
        except (json.JSONDecodeError, TypeError):
            print(f"[getSummary] JSON 파싱 실패 (시도 {attempt})")
            continue

        # 2) 필수 필드 검증
        missing = [key for key in SUMMARY_KEYS if key not in summary]
        if missing:
            print(f"[getSummary] 필수 필드 누락 {missing} (시도 {attempt})")
            continue

        return {key: summary[key] for key in SUMMARY_KEYS}

    return None
```

#### 결과
- 응답이 항상 place, time, cost 세 필드를 가진 동일한 구조로 반환되어, 프론트엔드에서 별도 예외 처리 없이 사용 가능
- 대화에서 합의되지 않은 항목은 null로 반환되어, 값이 임의로 생성되지 않음
- 검증 실패 시 재요청과 기본값 반환으로 요약 기능이 중단되지 않음
---

## 📈 성과

- 단순 키워드 일치 방식보다 문맥 기반 선호 비교가 가능하도록 매칭 로직 개선
- 외부 호출 최소화 구조를 통해 응답 속도 개선
- 사용자 입력 시 벡터 사전 저장 방식을 적용해 반복 계산 비용 감소
- 실시간 채팅 기능 구현으로 서비스 완성도 향상

## 💻 어플리케이션

<h3>실행 화면</h3>
<p align="center">
  <img src="images/campusta1.png" alt="화면1" width="700"><br><br>
  <img src="images/campusta2.png" alt="화면2" width="700"><br><br>
  <img src="images/campusta3.png" alt="화면3" width="700"><br><br>
  <img src="images/campusta4.png" alt="화면4" width="700"><br><br>
</p>
