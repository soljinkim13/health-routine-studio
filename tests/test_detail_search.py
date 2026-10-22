from studio.data import load,search_names

def test_names_english_korean_alias_and_no_results():
    items=load()
    exercise=next(e for e in items if e['id']=='One-Arm_Dumbbell_Row')
    for query in [exercise['name_ko'],exercise['name'].lower(),'One Arm Dumbbell Row',*exercise['aliases']]:
        assert exercise in search_names(items,query)
    assert search_names(items,'존재하지않는운동XYZ')==[]

def test_detail_search_ui_keeps_history_and_handles_no_result():
    from streamlit.testing.v1 import AppTest
    from studio.config import ROOT
    at=AppTest.from_file(ROOT/'app.py',default_timeout=60).run()
    at.session_state['histories']={'One-Arm_Dumbbell_Row':[{'role':'user','content':'기록 유지'}]}
    next(t for t in at.text_input if t.label=='운동 이름 검색').input('One Arm Dumbbell Row').run()
    assert not at.exception
    assert next(s for s in at.selectbox if s.label=='질문할 운동').value=='One-Arm_Dumbbell_Row'
    assert len(at.chat_message)==1
    next(t for t in at.text_input if t.label=='운동 이름 검색').input('존재하지않는운동XYZ').run()
    assert not at.exception
    assert any('검색된 운동이 없습니다' in w.value for w in at.warning)
    assert at.session_state['histories']['One-Arm_Dumbbell_Row']
