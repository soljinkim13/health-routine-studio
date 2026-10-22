import json,time
from pathlib import Path
import chromadb
from chromadb.config import Settings
from studio.config import DATA,ROOT
from studio.data import load
from studio import store
from studio.collect_docs import ensure_documents

if __name__=='__main__':
    # 기본 저장소를 건드리지 않고 빈 검증 DB로 정적→동적 수집을 입증한다.
    directory=DATA/'private'/'dynamic-verification'/str(int(time.time()))
    client=chromadb.PersistentClient(path=str(directory),settings=Settings(anonymized_telemetry=False))
    cols=(client.get_or_create_collection('exercise_meta'),client.get_or_create_collection('exercise_docs'))
    store.collections=lambda:cols
    import studio.collect_docs as collector
    collector.index_exercise_document=store.index_exercise_document
    collector.index_external=store.index_external
    items=load();selected=next(e for e in items if e['id']=='Dumbbell_Bench_Press')
    report={'before':[c.count() for c in cols]}
    store.index_items(items)
    report['after_static']=[c.count() for c in cols]
    question='이 운동의 수행 방법은? 동적 수집 확인'
    first=ensure_documents([selected],question)
    report['first_collection']=first
    report['after_first_question']=[c.count() for c in cols]
    second=ensure_documents([selected],question)
    report['repeat_cache_hit']=second['cache_hit']
    report['after_repeat']=[c.count() for c in cols]
    assert report['after_static']==[len(items),0]
    assert report['after_first_question'][1]>0
    assert report['after_first_question']==report['after_repeat']
    assert report['repeat_cache_hit']
    (ROOT/'docs/dynamic_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))
