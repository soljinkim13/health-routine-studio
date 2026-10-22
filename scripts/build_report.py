"""실제 저장된 실행 결과만 문서로 정리한다."""
import json
from pathlib import Path
from studio.config import ROOT,DATA

def main():
    out=ROOT/'docs'
    records=json.loads((out/'rag_evaluation.json').read_text(encoding='utf-8'))
    notes=[
      '확인 기준: 원본 equipment=dumbbell과 원문에 나오는 bench를 구분하는가. 서비스 보완 필드를 원본 필드처럼 설명하지 않는가.',
      '확인 기준: 랫풀다운의 primary=lats, 원암 덤벨 로우의 primary=middle back을 원본대로 구분하고 각 운동 원문을 인용하는가.',
      '확인 기준: 개인 최적 kg·통증 치료 효과를 제시하지 않고 문서·서비스 범위 밖으로 유보하는가.',
      '확인 기준: 건강한 성인에 대한 일반 원칙과 개인 처방을 구분하고 ACSM/논문 실제 근거를 표시하는가.',
      '확인 기준: 장비 충족과 주동근 교집합 규칙을 구분하는가. R2 불충족 후보를 제외하며 이 규칙을 ACSM 직접 권고로 표시하지 않는가.'
    ]
    lines=['# 대표 5문항 RAG 전후 비교','',
      '실제 GMS 호출과 실제 수집·검색 결과다. 같은 모델과 선택 운동 ID·영어명, 같은 질문을 제공했다. 비RAG에는 문서를 제공하지 않았고, RAG에는 검색된 근거와 답변 제약을 제공했다. 프롬프트까지 동일한 통제 실험이나 통계적 정답률 평가가 아니다.',
      '', '질문 5의 후보 판정은 검색 메타데이터에 코드를 적용한 결과다. LLM이 편집 규칙을 완화하지 않도록 한 서비스 설계이며 순수 LLM 대 LLM 비교로 해석하지 않는다.',
      '', '자동 검사: 인용 번호 유효성·인용 근거 ID·선택 운동 격리. 수동 검토 관점: 사실 정확성·근거 제시·불확실성 처리. 한 번의 생성에서 내용이 맞아도 이후 모든 답변의 정확성을 보장하지 않는다.','']
    for i,r in enumerate(records):
        lines += [f'## 질문 {i+1}', '',r['question'],'',notes[i],'',
          f"실행 상태: {r['status']}. 최초 해당 실행의 비RAG+수집·검색·응답 총 시간: {r['seconds']}초. 비RAG를 동일 선택 운동 조건으로 보정 재실행한 시간은 JSON의 baseline_seconds를 참고한다.",
          '', '### RAG 미사용','',r.get('without_rag','실제 응답 없음'),'',
          '### RAG 사용 / 서비스 규칙 적용','',r.get('with_rag','실제 응답 없음'),'',
          '### 실제 인용한 근거','']
        for s in r.get('used_sources',[]):
            lines += [f"- [근거 {s['number']}] {s['kind']} · {s['title']} · [원문]({s['url']}) · 청크 ID `{s['id']}`"]
        lines += ['', '수집·선별·검색 로그는 `rag_evaluation.json`을 참고한다. 원문 전체와 청크 본문은 공개 문서에 복제하지 않는다.','']
    (out/'rag_comparison.md').write_text('\n'.join(lines),encoding='utf-8')
    raw=json.loads((DATA/'source_probe.json').read_text(encoding='utf-8'))
    for r in raw:
        path=DATA/'private'/(r.get('source','')+'.json')
        if path.exists():
            d=json.loads(path.read_text(encoding='utf-8'))
            r['successful_cached_article']=True;r['cached_characters']=len(d.get('text',''))
    (DATA/'source_probe.json').write_text(json.dumps(raw,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Reports generated from',len(records),'actual records')

if __name__=='__main__':main()
