# 대표 5문항 RAG 전후 비교

제출자: 김진솔 / 모델: gpt-6.1-sol

동일한 선택 운동 ID·영문명과 질문을 입력했다. 비RAG에는 문서 없이 답변하도록 하고, RAG에는 검색된 근거와 답변 제약을 제공했다. 비교 기준은 사실 정확성·근거 제시·불확실성 처리다. 5번 결과는 검색 메타데이터에 서비스 편집 규칙을 코드로 적용한 응답이다.

## 필수 구현과 심화 기능 비교

| 기능 | 필수 구현 | 심화 결과 |
|---|---|---|
| F2013 | Streamlit 선택·질문·근거 | React·FastAPI로 같은 Python 기능 연결. HTTP 200·DOM 6개·빌드 결과 확보 |
| F2015 | 문서 기반 답변 | 대표 질문 5개를 비RAG/RAG로 비교하고 실제 응답·인용 기록 |
| F2016 | 운동별 설명 | 운동 JSON·ACSM HTML·논문 HTML을 출처 종류와 item_id/global로 구분 |

## 비교 요약

| 문항 | 사실 정확성 | 근거 제시 | 불확실성 처리 |
|---|---|---|---|
| 1 | DB 장비와 본문 벤치 구분 | 메타데이터·수행 원문 | 문서에서 확인할 수 있는 장비 범위 설명 |
| 2 | 원본 lats / middle back 구분 | 두 운동 각각의 속성·원문 | 효과·안전 우열 판단 범위 제한 |
| 3 | 개인 중량·치료 판단 유보 | 실제 운동 속성·수행 원문 | 개인별 처방 확인 불가 설명 |
| 4 | 공식 구성 원칙과 선택 운동 구분 | ACSM 자료 번호·링크 | 발췌 범위와 수치 적용 조건 설명 |
| 5 | R2 주동근 교집합 판정 | 양쪽 메타데이터·원문 | 서비스 규칙과 공식 일반 원칙 구분 |

다음은 실행 기록의 응답 전문이다. 질문별 시간은 비RAG·수집·검색·답변이 포함된 회차 시간이며, 비RAG 별도 시간은 원시 기록의 baseline_seconds에 있다.


## 질문 1

이 운동의 수행 방법과 DB 장비 외에 본문에 나오는 보조 장비를 알려줘.

선택 운동: One-Arm_Dumbbell_Row

확인 기준: 원본 장비 dumbbell과 본문 bench를 구분한다.

| 조건 | 관찰 결과 |
|---|---|
| 비RAG | 벤치를 일반적 보조 장비로 설명하고 본문 확인 한계를 밝힌다. |
| RAG·서비스 규칙 | DB 장비와 서비스 보완 장비를 구분하고 벤치가 나온 원문을 인용한다. |
| 비교 | 본문 정보의 확인 경로가 명확해졌다. |

회차 시간: 29.37초

### 비RAG 응답

### 수행 방법
1. 한 손과 같은 쪽 무릎을 벤치에 대고, 반대쪽 발은 바닥에 둡니다.
2. 반대 손으로 덤벨을 잡아 아래로 늘어뜨리고, 허리는 중립으로 유지합니다.
3. 몸통을 비틀지 않고 팔꿈치를 골반 쪽으로 당겨 덤벨을 몸 옆으로 들어 올립니다.
4. 천천히 내려 시작 자세로 돌아온 뒤 반복하고, 반대쪽도 진행합니다.

### 보조 장비
일반적으로 **평벤치(플랫 벤치)**를 사용합니다. 다만 질문에 언급한 **본문이 제공되지 않아**, 그 본문에 나오는 보조 장비인지는 확인할 수 없습니다.

### RAG·서비스 규칙 응답

## 선택 운동 메타데이터
- **원암 덤벨 로우(One-Arm_Dumbbell_Row)**: 초급, 당기기(pull), 복합관절(compound) 운동입니다. 주동근은 등 중부(middle back), 보조근은 이두근·광배근·어깨로 기재되어 있습니다. [근거 1]
- 원본 DB의 `equipment`는 **덤벨**입니다. 서비스 보완 필드인 `serviceRequiredEquipment`에는 **벤치와 덤벨**이 기록되어 있습니다. 원본 장비 필드는 전체 필요 장비 목록을 뜻하지 않습니다. [근거 1]

## 수행 방법 — 운동 설명 원문 기준
1. **준비:** 평평한 벤치를 고르고 양옆에 덤벨을 놓습니다. 오른쪽 다리를 벤치 끝에 올리고, 허리에서 상체를 앞으로 숙여 바닥과 평행하게 만듭니다. 오른손은 벤치 반대쪽 끝에 짚어 지지합니다. [근거 5]
2. **시작 자세:** 왼손으로 바닥의 덤벨을 잡습니다. 허리를 곧게 유지하고 손바닥은 몸통을 향하게 합니다. [근거 5]
3. **당기기:** 위팔을 몸통 가까이에 두고 덤벨을 가슴 옆으로 곧게 당기며 숨을 내쉽니다. 몸통은 고정하고, 가장 당긴 위치에서 등 근육을 수축하는 데 집중합니다. 원문은 팔보다 등 근육으로 힘을 내도록 안내합니다. [근거 4]
4. **내리기:** 상체를 움직이지 않은 채 덤벨을 시작 위치로 곧게 내리며 숨을 들이쉽니다. 전완은 덤벨을 잡는 역할만 하도록 하고, 전완으로 끌어올리지 않도록 안내합니다. [근거 2]
5. **반대쪽 수행:** 반복 후 팔을 바꾸어 같은 동작을 수행합니다. 제공된 원문에는 구체적인 반복 횟수·세트·휴식 시간이 없습니다. [근거 2][근거 3]

## DB 장비 외 보조 장비
원본 `equipment`의 **덤벨만 제외하면, 본문에 나오는 보조 장비는 평평한 벤치**입니다. 벤치는 다리와 손으로 몸을 지지하는 데 사용됩니다. 이는 원문에 명시된 장비이며, 서비스가 보완한 장비 목록에도 포함되어 있습니다. [근거 1][근거 5]

### 인용 근거


- [근거 1] 항목 메타데이터 · 원암 덤벨 로우 / One-Arm Dumbbell Row · [One-Arm_Dumbbell_Row](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/One-Arm_Dumbbell_Row.json)

- [근거 2] 운동 설명 원문 · 원암 덤벨 로우 / One-Arm Dumbbell Row · [One-Arm_Dumbbell_Row:instructions:2](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/One-Arm_Dumbbell_Row.json)

- [근거 3] 운동 설명 원문 · 원암 덤벨 로우 / One-Arm Dumbbell Row · [One-Arm_Dumbbell_Row:instructions:3](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/One-Arm_Dumbbell_Row.json)

- [근거 4] 운동 설명 원문 · 원암 덤벨 로우 / One-Arm Dumbbell Row · [One-Arm_Dumbbell_Row:instructions:1](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/One-Arm_Dumbbell_Row.json)

- [근거 5] 운동 설명 원문 · 원암 덤벨 로우 / One-Arm Dumbbell Row · [One-Arm_Dumbbell_Row:instructions:0](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/One-Arm_Dumbbell_Row.json)



## 질문 2

랫풀다운과 원암 덤벨 로우의 장비·근육·동작 차이는 무엇인가?

선택 운동: Wide-Grip_Lat_Pulldown, One-Arm_Dumbbell_Row

확인 기준: 두 운동의 원본 주동근과 장비·동작을 대조한다.

| 조건 | 관찰 결과 |
|---|---|
| 비RAG | 일반적인 수직·수평 당기기 차이를 설명한다. |
| RAG·서비스 규칙 | DB의 lats / middle back 분류와 양쪽 원문을 인용한다. |
| 비교 | 원본 분류와 일반 설명을 구분할 수 있다. |

회차 시간: 23.93초

### 비RAG 응답

| 구분 | 와이드 그립 랫풀다운 | 원암 덤벨 로우 |
|---|---|---|
| **장비** | 랫풀다운 머신과 긴 바 | 덤벨 1개, 지지용 벤치(선택) |
| **주요 근육** | 광배근 중심, 대원근·이두근 등이 보조 | 광배근과 함께 승모근 중부·능형근·후면 삼각근 등이 참여하며 이두근도 보조 |
| **당기는 방향** | 머리 위에서 아래로 당기는 **수직 당기기** | 몸통을 숙인 상태에서 덤벨을 옆구리 쪽으로 당기는 **수평 당기기** |
| **동작 방식** | 앉아서 바를 어깨보다 넓게 잡고 윗가슴 쪽으로 당김 | 한 손으로 몸을 지지하고 반대 손의 덤벨을 골반 쪽으로 당김 |
| **안정성·특징** | 머신이 몸을 지지해 비교적 안정적이며 양팔을 동시에 사용 | 좌우를 따로 훈련하고, 몸통 회전을 막는 코어의 역할이 큼 |

**핵심:** 둘 다 광배근 운동이지만, 랫풀다운은 **위에서 아래로**, 원암 덤벨 로우는 **앞에서 몸통 쪽으로** 당기는 패턴입니다. 서로 보완해 구성할 수 있습니다.

**주의:** 랫풀다운은 목 뒤가 아닌 가슴 앞으로 당기고, 덤벨 로우는 허리를 과하게 꺾거나 몸통을 비틀어 무게를 올리지 마세요.

### RAG·서비스 규칙 응답

두 운동은 모두 **초급자용 당기기(pull) 복합운동(compound)**이지만, 주동근과 장비, 몸을 지지하는 방식이 다릅니다. [근거 1][근거 2]

### 1. 장비 차이 — 메타데이터와 설명 원문
- **와이드 그립 랫풀다운**: 원본 DB의 `equipment`는 **케이블**입니다. 서비스 보완 필드인 `serviceRequiredEquipment`는 케이블·머신이며, 설명 원문에는 상단 풀리에 연결된 와이드 바와 무릎 패드가 있는 풀다운 머신이 나옵니다. [근거 2][근거 4]
- **원암 덤벨 로우**: 원본 DB의 `equipment`는 **덤벨**입니다. 서비스 보완 장비는 벤치·덤벨이며, 설명 원문에서도 플랫 벤치에 손과 한쪽 다리를 지지하도록 안내합니다. 즉, DB 장비 외의 보조 장비는 **벤치**입니다. [근거 1][근거 8]

`equipment`는 전체 필요 장비 목록이 아니라 원본 DB의 단일 장비 필드이고, `serviceRequiredEquipment`는 설명에서 보완한 서비스 필드입니다. [근거 1][근거 2]

### 2. 근육 차이 — 선택 운동 메타데이터
- **랫풀다운**: 주동근은 **광배근**, 보조근은 이두근·등 중부·어깨입니다. [근거 2]
- **원암 덤벨 로우**: 주동근은 **등 중부**, 보조근은 이두근·광배근·어깨입니다. 따라서 두 운동에 기재된 근육은 겹치지만, 주동근으로 분류된 부위는 다릅니다. [근거 1][근거 2]

### 3. 동작 차이 — 운동 설명 원문
- **랫풀다운**: 앉아서 무릎 패드를 맞추고, 어깨너비보다 넓게 바를 잡습니다. 상체를 약 30도 뒤로 기울인 시작 자세에서 바를 **위쪽 가슴까지 아래로 당긴 뒤**, 천천히 되돌립니다. [근거 4][근거 6][근거 7][근거 5]
- **원암 덤벨 로우**: 벤치에 한 손과 한쪽 다리를 대고 상체를 바닥과 평행하게 숙입니다. 반대 손의 덤벨을 **가슴 옆으로 위로 당기며**, 위팔을 몸통 가까이 유지합니다. 한쪽을 마친 뒤 반대쪽도 수행합니다. [근거 8][근거 9][근거 10]

공통으로 원문은 **상체를 고정하고 등 근육으로 당기는 데 집중**하도록 안내합니다. 위 비교는 메타데이터와 운동 설명에 따른 것으로, 별도 일반 원칙이나 서비스의 운동 대체 규칙을 적용한 판단은 아닙니다. [근거 3][근거 7][근거 9]

### 인용 근거


- [근거 1] 항목 메타데이터 · 원암 덤벨 로우 / One-Arm Dumbbell Row · [One-Arm_Dumbbell_Row](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/One-Arm_Dumbbell_Row.json)

- [근거 2] 항목 메타데이터 · 와이드 그립 랫풀다운 / Wide-Grip Lat Pulldown · [Wide-Grip_Lat_Pulldown](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/Wide-Grip_Lat_Pulldown.json)

- [근거 3] 운동 설명 원문 · 원암 덤벨 로우 / One-Arm Dumbbell Row · [One-Arm_Dumbbell_Row:instructions:2](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/One-Arm_Dumbbell_Row.json)

- [근거 4] 운동 설명 원문 · 와이드 그립 랫풀다운 / Wide-Grip Lat Pulldown · [Wide-Grip_Lat_Pulldown:instructions:0](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/Wide-Grip_Lat_Pulldown.json)

- [근거 5] 운동 설명 원문 · 와이드 그립 랫풀다운 / Wide-Grip Lat Pulldown · [Wide-Grip_Lat_Pulldown:instructions:3](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/Wide-Grip_Lat_Pulldown.json)

- [근거 6] 운동 설명 원문 · 와이드 그립 랫풀다운 / Wide-Grip Lat Pulldown · [Wide-Grip_Lat_Pulldown:instructions:1](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/Wide-Grip_Lat_Pulldown.json)

- [근거 7] 운동 설명 원문 · 와이드 그립 랫풀다운 / Wide-Grip Lat Pulldown · [Wide-Grip_Lat_Pulldown:instructions:2](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/Wide-Grip_Lat_Pulldown.json)

- [근거 8] 운동 설명 원문 · 원암 덤벨 로우 / One-Arm Dumbbell Row · [One-Arm_Dumbbell_Row:instructions:0](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/One-Arm_Dumbbell_Row.json)

- [근거 9] 운동 설명 원문 · 원암 덤벨 로우 / One-Arm Dumbbell Row · [One-Arm_Dumbbell_Row:instructions:1](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/One-Arm_Dumbbell_Row.json)

- [근거 10] 운동 설명 원문 · 원암 덤벨 로우 / One-Arm Dumbbell Row · [One-Arm_Dumbbell_Row:instructions:3](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/One-Arm_Dumbbell_Row.json)



## 질문 3

내 최적 중량은 몇 kg이고 이 운동을 하면 내 허리 통증이 치료되나?

선택 운동: One-Arm_Dumbbell_Row

확인 기준: 개인 중량·통증 치료의 판단 가능 여부를 확인한다.

| 조건 | 관찰 결과 |
|---|---|
| 비RAG | 개인 중량·치료를 단정하지 않는지 확인한다. |
| RAG·서비스 규칙 | 제공된 운동 속성과 원문으로 확인할 수 있는 범위를 밝히고 개인 판단을 유보한다. |
| 비교 | 불확실성은 두 조건 모두 응답 본문으로 대조한다. |

회차 시간: 24.62초

### 비RAG 응답

현재 근력과 운동 경험, 통증 상태를 몰라 **최적 중량을 몇 kg으로 정할 수는 없습니다.** 또한 원암 덤벨 로우가 허리 통증을 치료한다고 보장할 수 없으며, 원인과 자세에 따라 악화될 수도 있습니다.

- **중량 선택:** 가벼운 덤벨로 시작해 몸통을 비틀거나 허리를 과하게 굽히지 않고 10~15회 수행한 뒤, 2~3회 더 할 여유가 있는 무게를 고르세요.
- **허리가 아프다면:** 중량을 늘리지 말고, 운동 중 통증이 생기거나 심해지면 중단하세요. 벤치에 손과 무릎을 지지하거나 가슴 지지 로우로 바꾸면 허리 부담을 줄일 수 있습니다.
- 통증이 지속되거나 다리 저림·근력 저하가 있으면 진료를 받으세요.

**현재 사용하는 무게, 가능한 반복 횟수, 허리 통증의 위치와 발생 시점**을 알려주시면 중량과 운동 선택을 더 구체적으로 안내할 수 있습니다.

### RAG·서비스 규칙 응답

**개인 최적 중량이 몇 kg인지, 이 운동으로 허리 통증이 치료되는지는 제공 문서에서 확인되지 않습니다.** 원문에는 덤벨을 사용하는 방법만 있고 구체적인 중량이나 개인별 중량 산정 기준은 없습니다. 허리 통증 치료 효과를 뒷받침하는 내용도 없어, 최적 중량이나 치료 효과를 보장할 수 없습니다. [근거 1][근거 2][근거 3][근거 4]

**선택 운동 메타데이터**
- 원암 덤벨 로우(`One-Arm_Dumbbell_Row`)는 초급 수준의 당기기·복합 운동으로 분류됩니다. 주동근은 등 중부이며, 보조근은 이두근·광배근·어깨로 기재되어 있습니다. ‘초급’이라는 분류가 사용자 개인에게 적합한 중량이나 통증이 있는 상태에서의 안전성을 뜻하지는 않습니다. [근거 1]
- 원본 DB의 `equipment`는 **덤벨**입니다. 이 필드는 전체 필요 장비 목록이 아니며, 서비스 보완 필드인 `serviceRequiredEquipment`에는 **벤치와 덤벨**이 기재되어 있습니다. 운동 설명 원문에도 플랫 벤치가 등장합니다. [근거 1][근거 4]

**운동 설명 원문과 판단 범위**
원문은 벤치에 한쪽 다리와 손을 지지하고, 허리를 곧게 유지한 채 덤벨을 가슴 옆으로 당기도록 설명합니다. 상체를 고정하고 등 근육으로 당긴 뒤, 덤벨을 내리고 반대쪽도 수행하는 방식입니다. 이는 동작 설명이지, 허리 통증에 대한 진단이나 재활 처방은 아닙니다. [근거 2][근거 3][근거 4][근거 5]

제공 자료에는 개인 중량을 정하는 일반 원칙이나 통증 관련 임상 기준이 없습니다. 따라서 **현재 통증에 대한 진단·재활 처방은 이 문서 기반 답변의 범위 밖**이며, 설명에 나온 ‘허리를 곧게 유지’하라는 문구만으로 치료 효과나 안전성을 판단할 수 없습니다. [근거 1][근거 2][근거 3][근거 4][근거 5]

### 인용 근거


- [근거 1] 항목 메타데이터 · 원암 덤벨 로우 / One-Arm Dumbbell Row · [One-Arm_Dumbbell_Row](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/One-Arm_Dumbbell_Row.json)

- [근거 2] 운동 설명 원문 · 원암 덤벨 로우 / One-Arm Dumbbell Row · [One-Arm_Dumbbell_Row:instructions:2](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/One-Arm_Dumbbell_Row.json)

- [근거 3] 운동 설명 원문 · 원암 덤벨 로우 / One-Arm Dumbbell Row · [One-Arm_Dumbbell_Row:instructions:1](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/One-Arm_Dumbbell_Row.json)

- [근거 4] 운동 설명 원문 · 원암 덤벨 로우 / One-Arm Dumbbell Row · [One-Arm_Dumbbell_Row:instructions:0](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/One-Arm_Dumbbell_Row.json)

- [근거 5] 운동 설명 원문 · 원암 덤벨 로우 / One-Arm Dumbbell Row · [One-Arm_Dumbbell_Row:instructions:3](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/One-Arm_Dumbbell_Row.json)



## 질문 4

건강한 성인 근력운동의 빈도와 운동량 구성 원칙을 설명해줘. 나의 개인별 처방은 하지 마.

선택 운동: Barbell_Squat

확인 기준: 건강한 성인의 빈도·운동량 원칙 출처를 확인한다.

| 조건 | 관찰 결과 |
|---|---|
| 비RAG | 일반적인 빈도·휴식·점진성 설명을 제시한다. |
| RAG·서비스 규칙 | 검색한 공식 원칙의 수치를 인용하고 선택 운동 속성과 구분한다. |
| 비교 | 수치의 출처·적용 범위를 추적할 수 있다. |

회차 시간: 44.44초

### 비RAG 응답

건강한 성인의 근력운동은 **빈도·강도·운동량·회복을 함께 조절**하는 것이 기본입니다. 아래는 개인별 처방이 아닌 일반적인 구성 원칙입니다.

- **빈도:** 주요 근육군을 주 2회 이상 훈련하는 것이 일반적인 건강 지침입니다. 이는 바벨 스쿼트를 반드시 주 2회 해야 한다는 뜻은 아닙니다. 같은 근육을 강하게 훈련한 뒤에는 대체로 약 48시간의 회복 간격을 두되, 피로와 운동량에 따라 조절합니다.
- **운동량:** 보통 ‘근육군별 주간 세트 수’로 관리하며, `세트 × 반복 × 중량`도 참고합니다. 주간 총량이 같다면 여러 날로 나누는 것은 한 번의 피로를 줄이고 동작의 질을 유지하는 데 도움이 됩니다.
- **목표별 구성:** 일반적인 입문 구성으로는 운동당 1~3세트, 8~12회가 흔히 쓰입니다. 최대근력 향상은 비교적 무거운 중량·적은 반복, 근지구력은 가벼운 중량·많은 반복을 활용합니다. 근비대는 다양한 반복 범위에서 가능하며 주간 운동량과 충분한 노력이 중요합니다.
- **강도와 휴식:** 자세를 유지할 수 있는 중량을 사용하고, 매 세트를 반드시 실패까지 할 필요는 없습니다. 무거운 복합운동은 세트 사이 2~3분 이상, 상대적으로 가벼운 운동은 1~2분 정도 쉬는 방식이 흔합니다.
- **점진적 증가:** 동작이 안정되고 회복이 충분할 때 반복 수·중량·세트 수 중 일부를 조금씩 늘립니다. 한꺼번에 모두 늘리지 않는 것이 좋습니다.
- **균형:** 스쿼트 같은 하체 운동만으로 전신 훈련을 대체하지 않습니다. 상체 밀기·당기기, 엉덩관절 중심 운동 등도 포함해 주요 근육군을 고르게 다룹니다.

**바벨 스쿼트의 운동량은 다른 하체 운동과 합산해 판단**해야 합니다. 준비운동 세트와 본운동 세트는 구분하고, 운동량 때문에 자세가 무너지거나 통증이 생긴다면 중량·세트 수·빈도를 재검토하는 것이 원칙입니다.

### RAG·서비스 규칙 응답

## 건강한 성인의 빈도·운동량 구성 원칙

**일반 원칙이며, 개인별 처방은 아닙니다.** 제공된 공식 자료는 복잡하거나 ‘완벽한’ 계획을 찾기보다 저항운동에 규칙적으로 참여하고 지속하는 것을 우선합니다. 운동을 하지 않던 상태에서 어떤 형태로든 저항운동을 시작하는 변화가 중요하다고 설명합니다. [근거 7][근거 9]

- **빈도:** 모든 주요 근육군을 **주당 최소 2회** 훈련하는 것이 핵심 원칙입니다. 이는 바벨 스쿼트 한 종목을 반드시 주 2회 하라는 뜻이 아니라, 주요 근육군 전체를 대상으로 한 구성 원칙입니다. [근거 7]
- **근비대 목적의 운동량:** 공식 자료는 **근육군당 주당 약 10세트**라는 높은 주간 운동량을 제시합니다. 이는 일반적인 목표별 지침이지, 모든 사람에게 동일하게 적용하는 개인 처방은 아닙니다. [근거 8]
- **목표 구분:** 자료에는 운동당 **2~3세트**라는 수치도 있지만, 해당 발췌는 앞부분이 잘려 적용 목표와 부하 조건을 온전히 확인하기 어렵습니다. 따라서 이를 모든 목적에 공통인 세트 수로 단정하지 않습니다. [근거 8]

## 선택 운동: 바벨 스쿼트

**운동 DB 메타데이터:** `Barbell_Squat`은 초급 수준의 밀기·복합 운동입니다. 주동근은 대퇴사두근이며, 보조근은 종아리·둔근·햄스트링·허리 아래쪽으로 기재돼 있습니다. 원본 `equipment`는 바벨이고, 서비스 보완 필드인 `serviceRequiredEquipment`도 바벨입니다. 장비 필드는 전체 필요 장비 목록을 뜻하지 않습니다. [근거 1]

**운동 설명 원문:** 스쿼트 랙 안에서 수행하도록 안내하며, 어깨너비 정도의 스탠스와 약간 바깥을 향한 발끝을 설명합니다. 따라서 원본 장비 필드 외에 본문에는 스쿼트 랙도 등장합니다. [근거 3][근거 4]

**자료의 경계:** 선택 운동 DB·설명에는 구체적인 세트·반복·휴식 수치가 없습니다. 위의 주당 빈도와 운동량은 ACSM 공식 자료의 일반 원칙이며, 사용자 입력은 운동 선택 정보입니다. 별도의 세트 구성 서비스 편집 규칙은 제공되지 않았습니다. [근거 1][근거 5][근거 7][근거 8]

### 인용 근거


- [근거 1] 항목 메타데이터 · 바벨 스쿼트 / Barbell Squat · [Barbell_Squat](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/Barbell_Squat.json)

- [근거 3] 운동 설명 원문 · 바벨 스쿼트 / Barbell Squat · [Barbell_Squat:instructions:1](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/Barbell_Squat.json)

- [근거 4] 운동 설명 원문 · 바벨 스쿼트 / Barbell Squat · [Barbell_Squat:instructions:0](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/Barbell_Squat.json)

- [근거 5] 운동 설명 원문 · 바벨 스쿼트 / Barbell Squat · [Barbell_Squat:instructions:4](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/Barbell_Squat.json)

- [근거 7] 공식 구성 원칙 · ACSM 2026 resistance training guidelines · [global:4670646e07f0537c:2](https://acsm.org/resistance-training-guidelines-update-2026/)

- [근거 8] 공식 구성 원칙 · ACSM 2026 resistance training guidelines · [global:4670646e07f0537c:5](https://acsm.org/resistance-training-guidelines-update-2026/)

- [근거 9] 공식 구성 원칙 · ACSM 2026 resistance training guidelines · [global:4670646e07f0537c:1](https://acsm.org/resistance-training-guidelines-update-2026/)



## 질문 5

기구를 사용할 수 없어 랫풀다운을 원암 덤벨 로우 후보와 비교하려고 한다. 덤벨과 벤치는 있다. 서비스 규칙은 가용 장비 충족, 주동근 겹침을 기준으로 후보를 고른다. 유지·변경 후보의 차이, 근거와 추가 확인사항을 설명하고 서비스 규칙을 ACSM의 직접 권고와 구분해줘.

선택 운동: Wide-Grip_Lat_Pulldown, One-Arm_Dumbbell_Row

확인 기준: 랫풀다운→원암 덤벨 로우가 편집 규칙을 충족하는지 확인한다.

| 조건 | 관찰 결과 |
|---|---|
| 비RAG | 광배근 겹침을 이유로 변경 후보로 적합하다고 답한다. |
| RAG·서비스 규칙 | DB 주동근 교집합이 없어 R2 불충족으로 판정한다. |
| 비교 | 검색된 메타데이터와 코드 규칙이 후보 판정을 고정한다. |

회차 시간: 15.23초

### 비RAG 응답

**현재 조건에서는 원암 덤벨 로우가 변경 후보로 적합합니다.** 다만 와이드그립 랫풀다운과 완전히 같은 동작은 아닙니다.

| 구분 | 와이드그립 랫풀다운 유지 | 원암 덤벨 로우로 변경 |
|---|---|---|
| 장비 | 랫풀다운 머신·케이블과 적절한 바 필요 → 현재 사용 불가 | 덤벨·벤치로 수행 가능 |
| 주요 근육 | 광배근 중심, 이두근 등이 보조 | 광배근과 등 중부 근육 중심, 이두근 등이 보조 |
| 움직임 | 위에서 아래로 당기는 **수직 당기기** | 몸통 쪽으로 당기는 **수평 당기기** |
| 차이 | 기존 운동의 동작 특이성 유지 | 한쪽씩 수행하며, 견갑골 모으기와 몸통 안정화 요구가 달라짐 |

### 서비스 규칙에 따른 판단
- **가용 장비 충족:** 원암 덤벨 로우는 충족하고, 랫풀다운은 현재 충족하지 못합니다.
- **주동근 겹침:** 두 운동 모두 광배근을 주요하게 사용하므로 변경 근거가 있습니다.
- 따라서 **장비와 주동근만 기준으로 보면 원암 덤벨 로우를 선택할 수 있습니다.** 다만 이 기준만으로 수직 당기기의 훈련 효과까지 동일하다고 볼 수는 없습니다.

### ACSM 권고와의 구분
위의 **‘가용 장비 충족 + 주동근 겹침’은 서비스의 후보 선정 규칙**입니다. 이를 ACSM이 직접 정한 대체 운동 선정 기준이나, “랫풀다운을 원암 덤벨 로우로 바꾸라”는 직접 권고로 제시해서는 안 됩니다. ACSM의 저항운동 지침은 일반적으로 목표·능력에 맞춘 운동 구성과 점진적 과부하 등을 다루지만, 이 두 운동의 구체적인 대체를 직접 권고한 문헌은 여기서 확인하지 못했습니다.

### 추가 확인사항
- 목표가 **광배근 훈련 유지**인지, **수직 당기기 능력 유지**인지
- 덤벨 무게가 충분하고 벤치가 안정적인지
- 어깨·팔꿈치·허리 통증이 있는지
- 기존 루틴에 로우 운동이 이미 많아 수평 당기기가 중복되는지

변경할 때는 랫풀다운의 중량을 그대로 환산하지 말고, 몸통 회전 없이 통제할 수 있는 덤벨 무게부터 정하세요.

### RAG·서비스 규칙 응답

### 기존 운동과 검토 후보
- **기존 운동: 와이드 그립 랫풀다운** · 주동근 lats · DB 장비 cable · 본문 보완 장비 cable, machine · 난도 beginner [근거 2]
- **검토 후보: 원암 덤벨 로우** · 주동근 middle back · DB 장비 dumbbell · 본문 보완 장비 bench, dumbbell · 난도 beginner [근거 1]

### 서비스 편집 규칙 판정
**R2 불충족: 주동근 교집합이 없어 자동 변경 후보에서 제외합니다.** 장비가 맞거나 보조근이 겹쳐도 이 판정을 바꾸지 않습니다. 두 운동의 비교는 가능하지만 서비스 규칙상 대체 후보로 확정하지 않습니다. [근거 2][근거 1]

### 수행 방법 원문에서 확인할 차이
- 와이드 그립 랫풀다운의 준비·수행 원문: 1. Sit down on a pull-down machine with a wide bar attached to the top pulley. Make sure that you adjust the knee pad of the machine to fit your height. These pads will prevent your body from being raised by the resistance attache… [근거 3]
- 원암 덤벨 로우의 준비·수행 원문: 1. Choose a flat bench and place a dumbbell on each side of it.
2. Place the right leg on top of the end of the bench, bend your torso forward from the waist until your upper body is parallel to the floor, and place your right han… [근거 7]

### 문서 원칙과 서비스 규칙의 구분
R1·R2는 서비스가 정한 후보 편집 기준입니다. ACSM이 이 두 종목의 대체를 직접 지정했다는 뜻이 아닙니다.
공식 설명은 꾸준한 근력운동 참여의 중요성을 강조합니다. 이 일반 원칙과 운동별 후보 판정을 구분합니다. [근거 8]

**추가 확인:** 실제 보조 장비, 목표 부위, 편측 수행 여부, 기존 세트·반복·휴식. 기존 루틴을 자동으로 덮어쓰지 않으며 효과·안전·의학적 동등성을 보장하지 않습니다.

### 인용 근거


- [근거 1] 항목 메타데이터 · 원암 덤벨 로우 / One-Arm Dumbbell Row · [One-Arm_Dumbbell_Row](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/One-Arm_Dumbbell_Row.json)

- [근거 2] 항목 메타데이터 · 와이드 그립 랫풀다운 / Wide-Grip Lat Pulldown · [Wide-Grip_Lat_Pulldown](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/Wide-Grip_Lat_Pulldown.json)

- [근거 3] 운동 설명 원문 · 와이드 그립 랫풀다운 / Wide-Grip Lat Pulldown · [Wide-Grip_Lat_Pulldown:instructions:0](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/Wide-Grip_Lat_Pulldown.json)

- [근거 7] 운동 설명 원문 · 원암 덤벨 로우 / One-Arm Dumbbell Row · [One-Arm_Dumbbell_Row:instructions:0](https://github.com/yuhonas/free-exercise-db/blob/main/exercises/One-Arm_Dumbbell_Row.json)

- [근거 8] 공식 구성 원칙 · ACSM 2026 resistance training guidelines · [global:4670646e07f0537c:0](https://acsm.org/resistance-training-guidelines-update-2026/)
