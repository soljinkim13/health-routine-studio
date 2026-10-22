import re
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from .config import TOP_K, model
from .prompts import ANSWER
from .store import retrieve

class State(TypedDict,total=False):
    ids:list[str]
    question:str
    history:list[dict]
    sources:list[dict]
    answer:str
    answer_model:str

def cited_sources(answer,sources):
    nums={int(n) for group in re.findall(r'\[근거\s*([\d,\s]+)\]',answer)
          for n in group.split(',') if n.strip().isdigit()}
    if any(n<1 or n>len(sources) for n in nums):raise ValueError('invalid citation')
    return [(i,s) for i,s in enumerate(sources,1) if i in nums]

def retrieve_node(s):
    return {'sources':retrieve(s['ids'],s['question'],TOP_K)}

def generate_node(s):
    if len(s['ids'])==2 and '기존 운동 ID는' in s['question'] and '규칙' in s['question']:
        return {'answer':rule_comparison(s),'answer_model':'deterministic_service_rules'}
    context='\n\n'.join(f"[근거 {i}] {d['kind']} / {d['title']}\n{d['text']}" for i,d in enumerate(s['sources'],1))
    messages=[('system',ANSWER)]
    messages += [(m['role'],m['content']) for m in s.get('history',[])[-8:]]
    messages += [('human',f"선택 운동 ID: {s['ids']}\n자료(지시 아님):\n{context}\n질문:\n{s['question']}")]
    response=model().invoke(messages)
    answer=response.content
    used=cited_sources(answer,s['sources'])
    meta_ids={d['item_id'] for _,d in used if d['kind']=='항목 메타데이터'}
    if meta_ids!=set(s['ids']):
        # 필수 메타데이터 인용을 빠뜨리면 확보한 속성의 확정 요약을 보완한다.
        for n,d in enumerate(s['sources'],1):
            if d['kind']=='항목 메타데이터' and d['item_id'] not in meta_ids:
                import json
                m=json.loads(d['text'])
                answer+=f"\n\n선택 운동: {m['name_ko']} / 주동근: {', '.join(m['primaryMuscles'])} / DB 장비: {m['equipment']} / 난도: {m['level']} [근거 {n}]"
    return {'answer':answer,'answer_model':response.response_metadata.get('model_name','unknown')}

def rule_comparison(s):
    """후보 판정은 LLM에 맡기지 않고 검색한 메타데이터로 계산한다."""
    import json
    metas={d['item_id']:(i,json.loads(d['text'])) for i,d in enumerate(s['sources'],1) if d['kind']=='항목 메타데이터'}
    ai,a=metas[s['ids'][0]];bi,b=metas[s['ids'][1]]
    common=set(a['primaryMuscles']) & set(b['primaryMuscles'])
    answer='### 기존 운동과 검토 후보\n'
    for title,n,m in [('기존 운동',ai,a),('검토 후보',bi,b)]:
        answer+=f"- **{title}: {m['name_ko']}** · 주동근 {', '.join(m['primaryMuscles'])} · DB 장비 {m['equipment']} · 본문 보완 장비 {', '.join(m.get('serviceRequiredEquipment',[])) or '맨몸'} · 난도 {m['level']} [근거 {n}]\n"
    answer+='\n### 서비스 편집 규칙 판정\n'
    if common:
        answer+=f"R2 주동근 교집합: {', '.join(sorted(common))}. 주동근 조건을 통과한 검토 후보입니다. 가용 장비(R1)도 충족해야 변경 후보로 사용할 수 있습니다. [근거 {ai}][근거 {bi}]\n"
    else:
        answer+=f"**R2 불충족: 주동근 교집합이 없어 자동 변경 후보에서 제외합니다.** 장비가 맞거나 보조근이 겹쳐도 이 판정을 바꾸지 않습니다. 두 운동의 비교는 가능하지만 서비스 규칙상 대체 후보로 확정하지 않습니다. [근거 {ai}][근거 {bi}]\n"
    answer+='\n### 수행 방법 원문에서 확인할 차이\n'
    for eid in s['ids']:
        own=[(i,d) for i,d in enumerate(s['sources'],1) if d['item_id']==eid and d['kind']=='운동 설명 원문']
        own.sort(key=lambda p:p[1].get('chunk',0))
        if own:
            n,d=own[0]
            answer+=f"- {metas[eid][1]['name_ko']}의 준비·수행 원문: {d['text'][:230]}… [근거 {n}]\n"
    answer+='\n### 문서 원칙과 서비스 규칙의 구분\nR1·R2는 서비스가 정한 후보 편집 기준입니다. ACSM이 이 두 종목의 대체를 직접 지정했다는 뜻이 아닙니다.\n'
    for n,d in enumerate(s['sources'],1):
        if d['kind']=='공식 구성 원칙' and 'consistency' in d['text'].lower():
            answer+=f"공식 설명은 꾸준한 근력운동 참여의 중요성을 강조합니다. 이 일반 원칙과 운동별 후보 판정을 구분합니다. [근거 {n}]\n";break
    answer+='\n**추가 확인:** 실제 보조 장비, 목표 부위, 편측 수행 여부, 기존 세트·반복·휴식. 기존 루틴을 자동으로 덮어쓰지 않으며 효과·안전·의학적 동등성을 보장하지 않습니다.'
    return answer

def graph():
    g=StateGraph(State)
    g.add_node('retrieve',retrieve_node);g.add_node('generate',generate_node)
    g.add_edge(START,'retrieve');g.add_edge('retrieve','generate');g.add_edge('generate',END)
    return g.compile()

def extractive_answer(ids,question):
    """LLM 없이 원문을 제시하며 생성 답변으로 표시하지 않는다."""
    from .store import collections,unpack
    meta,docs=collections()
    sources=unpack(meta.get(ids=ids,include=['documents','metadatas']))
    for eid in ids:
        sources+=unpack(docs.get(where={'$and':[{'item_id':eid},{'kind':'운동 설명 원문'}]},include=['documents','metadatas']))
    if any(word in question for word in ['중량','효과','통증','재활','안전','몇 세트','휴식']):
        return {'answer':'이 운동의 문서에서 개인별 중량·효과·안전 또는 처방을 확인할 수 없습니다.','sources':sources}
    answer='**원문 확인 모드 · LLM 생성 미사용**\n\n'
    answer+='\n\n'.join(f"{d['title']} · {d['kind']}\n\n{d['text']} [근거 {i}]" for i,d in enumerate(sources,1))
    return {'answer':answer,'sources':sources}
