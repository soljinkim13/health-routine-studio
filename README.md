# 헬스 루틴 편집실

독립 프론트 개발 계약은 [프론트엔드 명세서](docs/frontend_specification.md)와 [인수인계 안내](docs/frontend_handoff_README.md)를 참고한다. 화면 디자인을 제외한 기능·상태·데이터·서비스 인터페이스를 정의한다.

운동 조건 검색 → 운동 선택 → 문서 기반 질문 → 두 운동 비교 → 기존 루틴 수정 후보 확인을 연결한다. 첨부 TSX 디자인을 반영한 React 화면과 FastAPI를 기본 실행으로 사용하며, 기존 Streamlit 앱도 보존했다. 개인별 중량·효과·안전을 보장하지 않으며 통증 진단·재활 처방은 제공하지 않는다.

검색·상세·추천 결과에서 운동을 담아 **06 내 루틴**에서 순서·세트·반복을 편집한다. 추천과 내 루틴의 **이 운동만 교체**는 장비·난도·주동근 조건을 지키며 해당 운동만 바꾼다. 부위 분포는 DB 주동근별 운동 수·세트 수를 코드로 집계한다. 내 루틴은 현재 세션에 유지되고 텍스트로 내려받을 수 있다. 재방문용 영구 저장은 제공하지 않는다.

## 실행

시스템 설명은 [간결한 상태 보고](docs/status_report.md)의 1번부터 읽는다. 상세한 설계 설명은 [기획 단계 상태 보고](docs/planning_status.md)에 있다. 운동 DB의 속성으로 운동을 찾고, 질문할 때 수집한 수행 방법·ACSM 설명·논문으로 설명과 비교의 근거를 제공하는 시스템이다.

현재 작업 폴더에서 PowerShell로 실행한다.

```powershell
.venv/Scripts/python.exe -m uvicorn studio.api:app --host 127.0.0.1 --port 8502 --workers 1
```

또는 `powershell -ExecutionPolicy Bypass -File ./run.ps1`. 브라우저 주소는 <http://127.0.0.1:8502>다. 기존 실습 서버와 포트를 구분했다.

새 환경에서는 다음 순서로 준비한다.

```powershell
python -m venv .venv
python -m pip --python .venv/Scripts/python.exe install -r requirements.txt
Copy-Item .env.example .env
# .env의 GMS_KEY를 직접 입력한다. 키를 채팅·소스·보고서에 넣지 않는다.
.venv/Scripts/python.exe -m scripts.collect
.venv/Scripts/python.exe -m scripts.index
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
powershell -ExecutionPolicy Bypass -File ./run.ps1
```

일부 Windows 환경에서 venv의 ensurepip가 실패해도 Python 실행 파일이 생성됐다면 위의 `pip --python` 방식으로 설치할 수 있다. 초기 모델 다운로드와 원문 수집에는 인터넷이 필요하다. 모델을 받은 뒤에는 캐시를 사용한다. GMS 기본 주소는 배포 실습의 `step0_llm.py`를 따르며, 답변 모델은 사용자 요청에 따라 gpt-6.1-sol로 변경했다. 최초 연결에 실패했던 키는 사용자 갱신 후 정상 호출을 확인했다.

**로컬 Chroma는 한 프로세스에서만 사용한다.** 앱 실행 중 별도 터미널에서 색인·검증 스크립트를 실행하지 않는다. 프로세스 잠금이 중복 실행을 거부한다. 앱 안의 여러 세션은 같은 연결을 공유한다.

React 빌드 결과와 `/api/*`를 같은 서버·주소에서 제공한다. 개발 시 `npm.cmd --prefix frontend run dev`는 Vite 개발 서버에서 `/api`를 8502로 전달한다. API 키는 Python 서버의 `.env`에만 두며 프론트 환경 변수로 넘기지 않는다. API의 색인·모델 요청은 같은 프로세스에서 직렬화한다. 기존 Streamlit을 실행하려면 기본 서버 종료 후 `run_streamlit.ps1`을 사용한다. 둘을 동시에 실행하지 않는다.

실제 연결 경로와 첨부 디자인에서 보완한 내용은 [디자인 연결 기록](docs/design_integration.md)에 있다.

## 두 종류의 RAG

| 구분 | RAG 1: 정적 항목 | RAG 2: 질문 시점 외부 문서 |
|---|---|---|
| 목적 | 조건에 맞는 운동 찾기·운동 속성 근거 | 수행 방법·비교·운동 구성 원칙 설명 |
| 데이터 | ID, 영문명, 한국어 검색명, 장비, 난도, 주·보조근 등 | 개별 운동 원문 instructions, ACSM 설명, 논문 본문 |
| 수집 시점 | 준비 스크립트 실행 | 선택 운동에 질문할 때 |
| 컬렉션 | `exercise_meta`: 운동당 1건 | `exercise_docs`: 문서 본문 청크 |
| 처리 | 명확한 조건은 코드 필터, 설명의 의미는 다국어 임베딩 검색 | 검색어 추출 → 실제 공식 검색 → 후보 선별 → 원문 수집 → 청킹·색인 → 의미 검색 |

현재 사용 데이터는 메타데이터 506건이며 새 저장소의 초기 설명 문서는 0건이다. 설명을 두 컬렉션에 복제하지 않는다. 같은 운동 DB를 출처로 쓰더라도 RAG 1에는 속성, RAG 2에는 질문 시 가져온 수행 방법 원문을 넣는다. 운동과 연결하지 않는 일반 구성 원칙 문서는 `global`로 구분한다.

확인된 공식 자료만 사용한다. 구성 원칙 질문은 ACSM 공식 검색 API에서 제목 후보를 찾고, 사전에 확인한 ACSM 설명·대응 논문만 허용한다. 전체 웹을 탐색하는 검색 엔진은 아니다. 선택 운동 자체의 원문은 LLM 선별 결과보다 우선한다. 캐시가 있으면 다시 다운로드하지 않는다.

## 사용 흐름

1. “덤벨과 벤치로 할 수 있는 초급 등 운동” 입력 후 해석된 조건을 확인한다.
2. 운동 카드에서 사진·근육·장비·난도를 보고 운동을 선택한다.
3. 상세 탭에서 질문한다. `문서 기반 AI 답변`은 GMS를 사용한다. `원문 확인`은 LLM 생성 없이 실제 원문을 제시한다.
4. 비교 탭에서 운동 두 개를 고른다. 표는 코드로 비교하고 설명은 문서 기반으로 생성한다.
5. 루틴은 `정확한 운동명 또는 ID | 세트 | 반복`을 한 줄에 하나씩 입력한다. 불명확한 이름은 연결하지 않고 확인 대상으로 남긴다.
6. 가용 장비 부족 운동의 후보와 차이를 확인하고 문서 비교를 실행한다. 자동으로 루틴을 덮어쓰지 않는다.

장비 필드는 전체 필요 장비가 아니다. 본문에 명시된 벤치·머신 등의 장비를 보수적으로 추가한 결과로 필터링한다. 이 추출에도 누락·과포함 가능성이 있으므로 실제 장비를 확인해야 한다. 보조근 빈 목록은 ‘미기재’다. 한국어 이름은 검색용 번역이며 영문 원명과 ID가 기준이다.

현재 자연어 필터는 명시한 장비·난도·부위 및 간단한 장비 제외 표현을 지원한다. 복잡한 부정·조건 조합이나 의료 조건을 완전히 해석하지 못한다. 해석 결과와 장비 확인란을 제공하며 사용자 확인이 필요하다.

## 데이터·환경

“쉬운/초보자용”은 초급, “적당히 어려운/조금 어려운”은 중급, “많이 어려운/매우 어려운/고급”은 원본의 전문가급(`expert`)으로 해석한다. 전문가급 24개를 실제 검색할 수 있다. “힘든”처럼 동작 난도와 부하가 모호한 표현은 직접 난도를 선택하도록 요청한다. 화면에서 해석을 확인·수정할 수 있다.

- 실제 원본 검사: 876개, strength 584개, 설명 누락 5개, 이미지 누락 3개, 장비 누락 77개, 중복 ID·이름 없음.
- 사용 범위: 유효한 strength 운동 506개 전체(초급 326·중급 156·전문가급 24). 기존 초·중급 후보 482개를 모두 포함하며 부위·장비별 할당이나 수량 제한은 없다. 설명이 없거나 기존 주요 장비 범위 밖인 항목만 제외한다. 전문가급 2개는 equipment가 `other`여서 이 기준에서 제외된다. 분포·결측·제외 사유와 원본 SHA256은 `data/audit.json`에 있다.
- Python 3.12.10. 핵심 라이브러리는 PDF·실습에 제시된 버전으로 고정했다.
- 임베딩은 로컬 `paraphrase-multilingual-MiniLM-L12-v2`. API 임베딩 비용 없이 한국어 질문과 영어 원문을 검색한다.
- 청크 110토큰, 중복 20토큰, Top-k 5. `.env`의 `CHUNK_TOKENS`, `CHUNK_TOKEN_OVERLAP`, `TOP_K`로 변경한다. 실제 입력 길이를 검사하며 모델 한도는 128토큰이다. 긴 메타데이터도 전체를 구간별로 임베딩해 평균·정규화하고 운동당 한 벡터를 유지한다.
- 임베딩·청크 설정 변경 시 앱을 종료하고 `python -m scripts.reindex`를 실행한다. 이미 수집한 문서만 캐시에서 복원한다. 정책이 다르면 앱에서 예전 벡터를 사용하지 않는다.
- 답변 생성은 `LLM_MODEL=gpt-6.1-sol`, 검색어 추출·후보 선별은 `RETRIEVAL_MODEL=gpt-5.4-nano`로 분리했다. GMS에서 요청 모델의 실제 응답을 확인했다. 다른 모델로 자동 대체하지 않는다.
- 음식·영양 데이터와 국민체력100 영상 데이터는 기본 구현에 포함하지 않는다.

## 수집·검증 명령

```powershell
# 앱을 종료한 상태에서 실행
.venv/Scripts/python.exe -m scripts.collect
.venv/Scripts/python.exe -m scripts.index --sample
.venv/Scripts/python.exe -m scripts.index
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe -m scripts.verify_dynamic
.venv/Scripts/python.exe -m scripts.verify_rag
```

`verify_dynamic`, `verify_rag`, 한국어 이름을 추가하는 `scripts.localize`는 GMS 호출 비용이 발생한다. 개발 중 확인한 공식 본문과 응답은 `data/private`에만 저장하며 Git에서 제외한다. 일반 실행에는 `probe_sources`를 먼저 실행할 필요가 없다. 그 스크립트는 출처 접근·이용조건 점검 기록용이다.

색인이 손상됐다면 모든 프로젝트 앱·CLI를 종료하고 `data/chroma`를 `data/private` 아래의 별도 복구 폴더로 이동해 보존한 뒤 `scripts.index`를 실행한다. 외부 문서는 다음 질문 때 수집 캐시에서 재색인한다. 원본 데이터와 `.env`를 지우지 않는다. `scripts.index --reset-docs`는 정상 저장소에서 설명 컬렉션만 비우는 검증 옵션이다.

## 제출 자료

- [요구사항 대조표](docs/requirements.md)
- [RAG 파이프라인 설계](docs/pipeline.md)
- [데이터 출처·이용 조건](docs/sources.md)
- [검증 결과·남은 항목](docs/verification.md)
- [5문항 RAG 전후 비교](docs/rag_comparison.md)
- [15시간 우선순위·실행 기록](docs/workplan.md)

개인 키·가상환경·모델·Chroma·원문 캐시를 공개 저장소나 제출 ZIP에 넣지 않는다. 데이터 원본의 재배포 가능 여부와 외부 문서 전체의 재배포 가능 여부를 구분한다.
