"""전체 후보 포함과 전문가급 검색·질문 시 원문 확보를 실제 검증한다."""
import json
from collections import Counter
from studio.config import DATA,ROOT
from studio.data import load,conditions,filter_items
from studio.store import collections,vectors
from studio.collect_docs import ensure_documents
from studio.rag import graph,cited_sources
from scripts.collect import eligible_items

if __name__=='__main__':
    items=load();byid={e['id']:e for e in items}
    raw=json.loads((DATA/'raw/exercises.json').read_text(encoding='utf-8'))
    original={e['id']:e for e in raw}
    expected={e['id'] for e in eligible_items(raw)}
    meta,docs=collections()
    assert set(byid)==expected==set(meta.get()['ids'])
    assert all(e['name']==original[e['id']]['name'] and e['instructions']==original[e['id']]['instructions'] for e in items)
    mapping=json.loads((DATA/'korean_names.json').read_text(encoding='utf-8'))
    assert all(e['id'] in mapping and e['name_ko']==mapping[e['id']] for e in items)
    found=filter_items(items,conditions('많이 어려운 등 운동'))
    assert found and all(e['level']=='expert' for e in found)
    ranking=meta.query(query_embeddings=vectors(['많이 어려운 등 운동']),n_results=meta.count())['ids'][0]
    ids={e['id'] for e in found}
    eid=next(i for i in ranking if i in ids)
    question='선택한 운동의 원본 난도와 수행 방법을 설명해줘. 개인별 적합성이나 안전성을 보장하지 말고 실제 문서를 인용해줘.'
    collection=ensure_documents([byid[eid]],question)
    result=graph().invoke({'ids':[eid],'question':question,'history':[]})
    used=cited_sources(result['answer'],result['sources'])
    assert any(d['kind']=='항목 메타데이터' and d['item_id']==eid for _,d in used)
    assert any(d['kind']=='운동 설명 원문' and d['item_id']==eid for _,d in used)
    report={'metadata_count':meta.count(),'data_count':len(items),'levels':dict(Counter(e['level'] for e in items)),
      'all_eligible_ids_present':True,'original_names_and_instructions_unchanged':True,
      'all_korean_names_present':True,'expert_search_query':'많이 어려운 등 운동','expert_results':[e['id'] for e in found],
      'selected_expert_id':eid,'collection':collection,'answer':result['answer'],'answer_model':result.get('answer_model'),
      'used_sources':[dict(number=n,**{k:v for k,v in d.items() if k!='text'}) for n,d in used]}
    (ROOT/'docs/expanded_dataset_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:report[k] for k in ['metadata_count','data_count','levels','all_eligible_ids_present','all_korean_names_present','selected_expert_id','answer_model']},ensure_ascii=False))
