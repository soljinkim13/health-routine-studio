from studio.data import load
from studio.routine import recommend,totals

def test_lower_body_covers_available_subregions():
    from studio.routine import BODY_GROUPS
    items=load()
    gear=sorted({g for e in items for g in e['requiredEquipment']})
    rows=recommend(items,gear,'beginner',BODY_GROUPS['하체'],6)
    covered={m for row in rows for m in row['exercise']['primaryMuscles']}
    assert set(BODY_GROUPS['하체'])<=covered

def test_specific_outer_thigh_keeps_only_outer_thigh_exercises():
    items=load()
    gear=sorted({g for e in items for g in e['requiredEquipment']})
    rows=recommend(items,gear,'beginner',['abductors'],10)
    assert rows
    assert all('abductors' in row['exercise']['primaryMuscles'] for row in rows)

def test_recommend_constraints_and_calculation():
    rows=recommend(load(),['dumbbell','bench'],'beginner',['middle back','lats'],4,2,8)
    assert rows and len(rows)<=4
    assert len({r['exercise']['id'] for r in rows})==len(rows)
    for row in rows:
        e=row['exercise']
        assert e['level']=='beginner'
        assert set(e['requiredEquipment'])<= {'dumbbell','bench'}
        assert set(e['primaryMuscles']) & {'middle back','lats'}
    assert totals(rows)['sets']==2*len(rows)

def test_recommend_no_equipment_does_not_relax_constraints():
    rows=recommend(load(),[],'beginner',[],5)
    assert all(not row['exercise']['requiredEquipment'] for row in rows)

def test_recommend_ui():
    from streamlit.testing.v1 import AppTest
    from studio.config import ROOT
    at=AppTest.from_file(ROOT/'app.py',default_timeout=60).run()
    next(b for b in at.button if b.label=='루틴 추천하기').click().run()
    assert not at.exception
    assert at.session_state['recommendation']
    next(s for s in at.selectbox if s.label=='추천 부위').select('허벅지 바깥쪽').run()
    next(b for b in at.button if b.label=='루틴 추천하기').click().run()
    assert not at.exception
    assert all('abductors' in r['exercise']['primaryMuscles'] for r in at.session_state['recommendation'])
    assert not any('전문가 조언을 대신하지 않습니다' in x.value for x in at.info)
    assert any(x.label=='수행 방법 영어 원문' for x in at.expander)
