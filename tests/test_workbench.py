from copy import deepcopy
from studio.data import load
from studio.workbench import add_rows,alternatives,replace_row,distribution


def test_add_dedup_and_single_replacement_preserves_other_rows():
    items=load();byid={e['id']:e for e in items}
    rows=add_rows([], [{'exercise':byid['One-Arm_Dumbbell_Row'],'sets':4,'reps':12},
                       {'exercise':byid['Dumbbell_Bench_Press'],'sets':2,'reps':8}])
    assert len(add_rows(rows,rows))==2
    original=deepcopy(rows)
    candidates=alternatives(rows[0],items,['dumbbell','bench'],[r['exercise']['id'] for r in rows])
    assert candidates
    for e in candidates:
        assert e['level']==rows[0]['exercise']['level']
        assert set(e['requiredEquipment'])<= {'dumbbell','bench'}
        assert set(e['primaryMuscles']) & set(rows[0]['exercise']['primaryMuscles'])
        assert e['id'] not in {r['exercise']['id'] for r in rows}
    changed=replace_row(rows,0,candidates[0])
    assert changed[1]==original[1]
    assert changed[0]['uid']==original[0]['uid']
    assert (changed[0]['sets'],changed[0]['reps'])==(4,12)
    assert rows==original


def test_distribution_counts_sets_and_zeros():
    rows=[{'exercise':{'primaryMuscles':['chest','triceps']},'sets':3},
          {'exercise':{'primaryMuscles':['chest']},'sets':2}]
    data=distribution(rows)
    assert data['chest']['세트 수']==5 and data['chest']['운동 수']==2
    assert data['triceps']['세트 수']==3
    assert data['abductors']['세트 수']==0


def test_add_edit_reorder_delete_and_recommendation_swap_ui():
    from streamlit.testing.v1 import AppTest
    from studio.config import ROOT
    at=AppTest.from_file(ROOT/'app.py',default_timeout=60).run()
    next(b for b in at.button if b.key=='add-detail').click().run()
    assert not at.exception
    assert len(at.session_state['my_routine'])==1
    next(b for b in at.button if b.key=='add-detail').click().run()
    assert len(at.session_state['my_routine'])==1
    next(b for b in at.button if b.label=='루틴 추천하기').click().run()
    next(b for b in at.button if b.label=='추천 루틴 전체 담기').click().run()
    assert not at.exception
    rows=deepcopy(at.session_state['my_routine']);assert len(rows)>1
    uid=rows[0]['uid']
    next(n for n in at.number_input if n.key=='sets-'+uid).set_value(4).run()
    assert at.session_state['my_routine'][0]['sets']==4
    next(b for b in at.button if b.key=='down-'+uid).click().run()
    assert at.session_state['my_routine'][1]['uid']==uid
    next(b for b in at.button if b.key=='delete-'+uid).click().run()
    assert all(r['uid']!=uid for r in at.session_state['my_routine'])
    own_before=deepcopy(at.session_state['my_routine'])
    own_apply=next(b for b in at.button if b.key and b.key.startswith('my-swap-') and b.key.endswith('-apply'))
    own_apply.click().run()
    assert not at.exception
    own_after=at.session_state['my_routine']
    changed=[i for i in range(len(own_before)) if own_before[i]['exercise']['id']!=own_after[i]['exercise']['id']]
    assert len(changed)==1
    index=changed[0]
    assert own_after[index]['sets']==own_before[index]['sets']
    assert own_after[index]['reps']==own_before[index]['reps']
    assert all(own_before[i]==own_after[i] for i in range(len(own_before)) if i!=index)
    before=deepcopy(at.session_state['recommendation'])
    apply=next(b for b in at.button if b.key and b.key.startswith('rec-swap-') and b.key.endswith('-apply'))
    apply.click().run()
    assert not at.exception
    after=at.session_state['recommendation']
    differences=[i for i in range(len(before)) if before[i]['exercise']['id']!=after[i]['exercise']['id']]
    assert len(differences)==1
    index=differences[0]
    assert (before[index]['sets'],before[index]['reps'])==(after[index]['sets'],after[index]['reps'])
    assert all(before[i]==after[i] for i in range(len(before)) if i!=index)
