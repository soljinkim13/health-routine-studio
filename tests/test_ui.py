from streamlit.testing.v1 import AppTest
from pathlib import Path

def test_ui_and_per_item_history():
    at=AppTest.from_file(Path(__file__).resolve().parents[1]/'app.py',default_timeout=60).run()
    assert not at.exception
    at.session_state['histories']={'One-Arm_Dumbbell_Row':[{'role':'user','content':'이 운동 질문'}]}
    next(x for x in at.selectbox if x.label=='질문할 운동').select('One-Arm_Dumbbell_Row').run()
    assert not at.exception
    assert len(at.chat_message)==1
    next(x for x in at.selectbox if x.label=='질문할 운동').select('Wide-Grip_Lat_Pulldown').run()
    assert len(at.chat_message)==0
    next(x for x in at.selectbox if x.label=='질문할 운동').select('One-Arm_Dumbbell_Row').run()
    assert len(at.chat_message)==1

def test_card_selection():
    at=AppTest.from_file(Path(__file__).resolve().parents[1]/'app.py',default_timeout=60).run()
    next(b for b in at.button if b.label=='조건으로 찾기').click().run(timeout=60)
    assert not at.exception
    cards=[b for b in at.button if b.label=='이 운동 선택']
    assert len(cards)>0
    cards[0].click().run()
    assert not at.exception
    assert at.session_state['main_tab']=='02 운동 상세 · 질문'

def test_expert_and_ambiguous_difficulty_not_ignored():
    at=AppTest.from_file(Path(__file__).resolve().parents[1]/'app.py',default_timeout=60).run()
    at.text_input[0].input('많이 어려운 등 운동').run()
    assert any('전문가급(expert)' in x.value for x in at.info)
    next(b for b in at.button if b.label=='조건으로 찾기').click().run()
    from studio.data import load
    items={e['id']:e for e in load()}
    found=at.session_state['results']
    assert found and all(items[eid]['level']=='expert' for eid in found)
    at.text_input[0].input('힘든 등 운동').run()
    assert next(b for b in at.button if b.label=='조건으로 찾기').disabled
