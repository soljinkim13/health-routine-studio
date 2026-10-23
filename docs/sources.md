# 데이터 출처와 이용 조건

제출자: 김진솔 / 자료 확인일: 2026-10-21~22

| 자료 | 확보 내용·용도 | 이용 조건·배포 방식 |
|---|---|---|
| [free-exercise-db](https://github.com/yuhonas/free-exercise-db) | 전체 운동 JSON 876건, 사용 운동 506건. 속성·수행 원문·사진 경로 | [Unlicense](https://github.com/yuhonas/free-exercise-db/blob/main/LICENSE.md). 원문 ID·영문명·출처 보존, JSON·라이선스 동봉. 사진은 원문 이미지 주소로 표시 |
| [ACSM 2026 공식 설명](https://acsm.org/resistance-training-guidelines-update-2026/) | 공식 HTML 본문 3818자. 빈도·운동량·강도·점진성 구성 원칙 | 웹페이지 열람 조건에 따라 원문은 로컬 비공개 캐시로 관리. 제출물은 출처·원문 링크·자체 설계 설명을 제공 |
| [PMC12965823](https://pmc.ncbi.nlm.nih.gov/articles/PMC12965823/) | ACSM Position Stand 대응 논문 본문. 공식 구성 원칙 보완 | 원문 표기 CC BY-NC-ND 4.0. 저자·출처·비상업·변경 금지 조건을 구분해 기록. 제출물은 서지·링크·자체 기술 설명을 제공하고 본문·청크는 로컬 캐시로 관리 |

논문: Currier BS, D’Souza AC 외. *American College of Sports Medicine Position Stand. Resistance Training Prescription for Muscle Function, Hypertrophy, and Physical Performance in Healthy Adults: An Overview of Reviews*. Medicine & Science in Sports & Exercise. 2026;58(4):851–872. DOI: [10.1249/MSS.0000000000003897](https://doi.org/10.1249/MSS.0000000000003897).

## 원본과 가공 정보

원본 출처는 [전체 JSON](https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/dist/exercises.json)이다. 수집일·원본 해시·항목 수·분포·결측은 audit.json에 저장했다. 원본 ID와 영어 설명을 보존하고, 한국어 이름·별칭은 검색 보조 정보로 추가했다. 본문에 명시된 장비는 serviceRequiredEquipment로 분리했다.

현재 기준은 strength·초급/중급/전문가급·수행 설명 있음·지원 장비다. 지원 장비는 dumbbell, barbell, cable, machine, body only, kettlebells, bands다. 유효 운동 전체 506건을 사용하며 초·중급 482건과 전문가급 24건을 포함한다.

사진·force·mechanic·보조근 결측은 화면에서 미제공·미기재로 표시한다. DB 장비 필드와 수행 본문의 보조 장비를 함께 확인하며, 보조근 빈 목록의 의미를 미기재로 유지한다.

## 외부 자료의 수집과 연결

운동 원문은 원본 ID의 개별 JSON과 영어 이름을 대조한다. 구성 원칙 문서는 확인한 ACSM 공식 URL과 대응 논문을 global 자료로 연결한다. 네트워크 응답의 성공 상태와 본문 내용까지 확인해 캐시한다.

수집 요청은 User-Agent, 타임아웃, 429/5xx 재시도·backoff, 호출 간격을 적용한다. 운동 원문·검색어·질문별 선별 결과를 캐시해 반복 호출을 줄인다. 출처 URL·제목·종류는 청크 메타데이터와 인용 목록에 유지한다.

사용자 환경 설정은 서버 .env로 관리하고, 제출용 .env.example에는 설정 항목과 기본값을 제공한다.
