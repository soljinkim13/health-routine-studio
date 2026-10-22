import pytest
from studio.data import load,conditions,filter_items
from studio.routine import parse_routine,edit,totals
from studio.rag import cited_sources,extractive_answer
from studio.store import retrieve,collections,index_items,chunks

def test_data_and_filters():
    items=load();assert len(items)>=100
    c=conditions('덤벨과 벤치로 할 수 있는 초급 등 운동')
    found=filter_items(items,c)
    assert found
    for e in found:
        assert e['level']=='beginner'
        assert set(e['primaryMuscles']) & {'lats','middle back','lower back'}
        assert set(e['requiredEquipment'])<={'dumbbell','bench'}
    found=filter_items(items,conditions('머신 없이 초급 등 운동'))
    assert all('machine' not in e['requiredEquipment'] for e in found)

def test_item_documents_and_isolation():
    eid='One-Arm_Dumbbell_Row'
    sources=retrieve([eid],'수행 방법',3)
    assert sources[0]['kind']=='항목 메타데이터'
    assert any(s['kind']=='운동 설명 원문' for s in sources)
    assert all(s['item_id'] in [eid,'global'] for s in sources)
    assert len({(s['url'],s['text']) for s in sources})==len(sources)

def test_actual_citations_only():
    assert cited_sources('A [근거 2, 3]',[{}, {}, {}])==[(2,{}),(3,{})]
    assert cited_sources('확인 불가',[{}])==[]
    with pytest.raises(ValueError):cited_sources('A [근거 99]',[{}])

def test_missing_facts_abstain():
    r=extractive_answer(['One-Arm_Dumbbell_Row'],'개인 최적 중량은?')
    assert '확인할 수 없습니다' in r['answer']
    assert not cited_sources(r['answer'],r['sources'])

def test_routine_rules_and_calculation():
    items=load();rows,unknown=parse_routine('One-Arm_Dumbbell_Row | 3 | 10\n모르는 운동 | 3 | 10',items)
    assert len(rows)==1 and len(unknown)==1
    assert totals(rows)=={'sets':3,'minutes':4.5}
    result=edit(rows,items,['dumbbell','bench'])
    assert result[0]['status']=='유지'
    result=edit(rows,items,['barbell'])
    assert result[0]['status']=='변경 후보'
    assert all(set(e['requiredEquipment'])<={'barbell'} for e in result[0]['candidates'])

def test_repeat_index_does_not_grow():
    before=[c.count() for c in collections()]
    index_items(load())
    assert [c.count() for c in collections()]==before

def test_chunks():
    from studio.store import token_count,encoder
    text=' '.join(f'운동 동작 장비 bench dumbbell technique {i}' for i in range(100))
    pieces=chunks(text)
    assert len(pieces)>1
    assert all(token_count(p)<=encoder().max_seq_length for p in pieces)
    assert 'technique 99' in pieces[-1]

def test_chunk_setting_changes_restore(monkeypatch):
    from studio import store
    e=next(e for e in load() if e['id']=='One-Arm_Dumbbell_Row')
    text='\n'.join(f'{i}. {s}' for i,s in enumerate(e['instructions'],1))
    col=collections()[1]
    before=len(col.get(where={'doc_id':e['id']+':instructions'})['ids'])
    with monkeypatch.context() as m:
        m.setattr(store,'SIZE',60);m.setattr(store,'OVERLAP',10)
        store.index_exercise_document(e,text)
        changed=len(col.get(where={'doc_id':e['id']+':instructions'})['ids'])
    store.index_exercise_document(e,text)
    assert changed>before
    assert len(col.get(where={'doc_id':e['id']+':instructions'})['ids'])==before

def test_top_k_changes_principle_sources():
    one=retrieve(['Barbell_Squat'],'건강한 성인 빈도 운동량 구성 원칙',1)
    five=retrieve(['Barbell_Squat'],'건강한 성인 빈도 운동량 구성 원칙',5)
    assert len(five)>len(one)
    assert all(s['item_id'] in ['Barbell_Squat','global'] for s in five)

def test_missing_key(monkeypatch):
    from studio import config
    monkeypatch.setattr(config,'load_dotenv',lambda *a,**k:None)
    monkeypatch.delenv('GMS_KEY',raising=False)
    with pytest.raises(ValueError,match='GMS_KEY missing'):config.model()

def test_rule_excludes_primary_muscle_mismatch():
    from studio.rag import rule_comparison
    ids=['Wide-Grip_Lat_Pulldown','One-Arm_Dumbbell_Row']
    src=retrieve(ids,'서비스 편집 규칙과 루틴 수정',5)
    answer=rule_comparison({'ids':ids,'sources':src})
    assert 'R2 불충족' in answer and '자동 변경 후보에서 제외' in answer
    assert {d['item_id'] for _,d in cited_sources(answer,src) if d['kind']=='항목 메타데이터'}==set(ids)

@pytest.mark.parametrize('question,expected',[
    ('쉬운 등 운동',['beginner']),('초보자용 운동',['beginner']),
    ('적당히 어려운 운동',['intermediate']),('조금 어려운 운동',['intermediate']),
    ('많이 어려운 운동',['expert']),('매우 어려운 운동',['expert']),('전문가급 운동',['expert'])])
def test_natural_difficulty(question,expected):
    result=conditions(question)
    assert result['levels']==expected and not result['needs_clarification']
    if expected==['expert']:
        found=filter_items(load(),result)
        assert found and all(e['level']=='expert' for e in found)

def test_ambiguous_difficulty_asks_instead_of_guessing():
    assert conditions('힘든 운동')['needs_clarification']
    assert conditions('초급 또는 중급 운동')['needs_clarification']

def test_long_metadata_embedding_covers_end():
    from studio.store import token_windows,token_count,encoder,vectors
    from studio.data import meta_text
    e=load()[0];text=meta_text(e)
    windows=token_windows(text,110,20)
    assert len(windows)>1 and windows[-1].endswith(text[-30:])
    assert all(token_count(w)<=encoder().max_seq_length for w in windows)
    result=vectors([text])
    assert len(result)==1 and len(result[0])==384

def test_principles_keep_frequency_and_volume_evidence():
    sources=retrieve(['Barbell_Squat'],'건강한 성인의 빈도와 운동량 구성 원칙',5)
    text=' '.join(s['text'].lower() for s in sources if s['kind']=='공식 구성 원칙')
    assert 'twice a week' in text and '10 sets' in text

def test_all_eligible_candidates_are_included_without_sampling():
    import json
    from studio.config import DATA
    from scripts.collect import eligible_items
    raw=json.loads((DATA/'raw/exercises.json').read_text(encoding='utf-8'))
    expected=eligible_items(raw)
    actual=load()
    assert {e['id'] for e in actual}=={e['id'] for e in expected}
    assert len(actual)==len({e['id'] for e in actual})==len(expected)
    assert any(e['level']=='expert' for e in actual)
    assert len(actual)>180

@pytest.mark.parametrize('query,muscle',[('전완 운동','forearms'),('승모 운동','traps'),('목 운동','neck')])
def test_additional_body_parts(query,muscle):
    found=filter_items(load(),conditions(query))
    assert found and all(muscle in e['primaryMuscles'] for e in found)
