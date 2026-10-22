"""기존 원문 캐시를 보존하며 새 토큰 정책으로 두 컬렉션을 재색인한다."""
import os
os.environ['STUDIO_REINDEX']='1'
import json
from studio.config import DATA
from studio.data import load
from studio.store import collections,index_items,index_exercise_document,index_external,policy

if __name__=='__main__':
    items=load();byid={e['id']:e for e in items}
    meta,docs=collections()
    inventory=docs.get(include=['metadatas'])
    fetched_ids={m['item_id'] for m in inventory['metadatas'] if m['item_id']!='global'}
    fetched_kinds={m['kind'] for m in inventory['metadatas'] if m['item_id']=='global'}
    old_counts=[meta.count(),docs.count()]
    marker=DATA/'chroma/.reindex-in-progress';marker.write_text('reindex running',encoding='utf-8')
    index_items(items)
    # 아직 질문하지 않은 운동 설명을 새로 선색인하지 않는다.
    for eid in sorted(fetched_ids):
        e=byid[eid];path=DATA/'private'/(eid+'-original.json')
        if not path.exists():raise ValueError('이미 수집했던 원문 캐시가 없습니다: '+eid)
        source=json.loads(path.read_text(encoding='utf-8'))
        text='\n'.join(f'{i}. {t}' for i,t in enumerate(source['instructions'],1))
        index_exercise_document(e,text)
    for name,kind in [('acsm','공식 구성 원칙'),('pmc','논문 원문')]:
        if kind in fetched_kinds:index_external(json.loads((DATA/'private'/(name+'.json')).read_text(encoding='utf-8')))
    report={'before':old_counts,'after':[meta.count(),docs.count()],'policy':policy(),
            'restored_exercise_documents':sorted(fetched_ids),'restored_general_sources':sorted(fetched_kinds)}
    (DATA.parent/'docs/reindex_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    marker.unlink()
    print(json.dumps(report,ensure_ascii=False))
