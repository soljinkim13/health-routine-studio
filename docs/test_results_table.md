# 테스트 결과표

제출자: 김진솔

| 번호 | 입력·확인 항목 | 확인 결과 | 근거 |
|---|---|---|---|
| T01 | 항목 수·속성 전문 | 원본 876·사용 506, 메타데이터 전체 필드와 입력 길이 대조 | audit.json, embedding.json |
| T02 | 같은 데이터 재색인 | 동일 ID 적재 후 건수 유지 | tests.txt, test_repeat_index_does_not_grow |
| T03 | 질문 시 수집·재질문 | 질문 후 본문 3청크, 반복 후 3청크·cache_hit=true | dynamic.json |
| T04 | 검색어·후보 | queries·selected·rejected·failures 기록, 선택 운동 자체 문서 포함 | rag_evaluation.json |
| T05 | 청크 설정 변경 | 110/20 → 60/10에서 건수 증가, 원복 후 건수 복원 | tests.txt, test_chunk_setting_changes_restore |
| T06 | Top-k 변경 | 1·5에서 원칙 근거 수 차이 | tests.txt, test_top_k_changes_principle_sources |
| T07 | 다른 운동 혼입 | 선택 ID의 운동 설명만 포함 | tests.txt, test_item_documents_and_isolation |
| T08 | 인용 번호 | 실제 인용만 표시, 범위 밖 번호 처리 | tests.txt, test_actual_citations_only |
| T09 | 정보 부족 | 개인 중량·통증 치료 질문에 확인 불가 응답 | rag_evaluation.json 질문 3 |
| T10 | 대화 분리·보존 | 운동 전환·검색 후 대화 유지 | detail_search.json, tests.txt |
| T11 | 조건 탐색 | 장비·주동근·난도 조건 충족, 전문가급 검색 | design_http.json, expanded.json |
| T12 | 루틴 편집 규칙 | 장비·주동근 교집합 검사, 다른 행·세트·반복 보존 | workbench.json, design_http.json |
| T13 | 부위 추천 | 하체 세부 6부위, 허벅지 바깥쪽 단일 조건 | body_region.json |
| T14 | 모듈·요청 처리 | 수집·색인·검색·생성·UI 분리, 간격·재시도·캐시 확인 | 소스코드/studio, 소스코드/scripts |
| T15 | 제출 파일 | 파일별 해시·개인 키 검사·문서 링크 대조 | package_manifest.json |
