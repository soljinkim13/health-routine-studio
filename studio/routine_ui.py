"""추천 결과와 내 루틴에서 공유하는 부위 분포·교체 UI."""
import pandas as pd
import streamlit as st
from .data import MUSCLE_LABELS,level_label,EQUIPMENT
from .workbench import alternatives,replace_row,distribution


def show_distribution(rows,key,targets=()):
    if not rows:return
    data=distribution(rows)
    active=[v for v in data.values() if v['운동 수']]
    st.markdown('**부위별 구성**')
    if active:
        st.bar_chart(pd.DataFrame(active),x='부위',y='세트 수',horizontal=True)
        st.dataframe(active,hide_index=True,width='stretch')
    missing=[MUSCLE_LABELS.get(m,m) for m in (targets or MUSCLE_LABELS) if m in data and not data[m]['운동 수']]
    if missing:st.caption('현재 포함되지 않은 주동근: '+', '.join(missing))
    st.caption('원본 DB의 주동근 기준입니다. 한 운동에 주동근이 여러 개면 각 부위에 세트를 중복 집계합니다. 실제 자극량이나 균형의 적정성을 뜻하지 않습니다.')


def swap_controls(rows,index,items,available,state_key,prefix,level=None,muscles=(),ask=None):
    row=rows[index];original=row['exercise']
    candidates=alternatives(row,items,available,[r['exercise']['id'] for r in rows],level,muscles)
    with st.expander('이 운동만 교체',expanded=False):
        st.caption('가용 장비·난도를 지키고 기존 주동근이 겹치는 운동만 표시합니다. 나머지 운동·순서·세트·반복은 유지합니다.')
        if not candidates:
            st.info('현재 조건에 맞는 다른 후보가 없습니다. 장비나 난도를 확인하세요.');return
        candidate_id=st.selectbox('교체 후보',[e['id'] for e in candidates],
            format_func=lambda eid:next(e['name_ko']+' / '+e['name'] for e in candidates if e['id']==eid),key=prefix+'-candidate')
        candidate=next(e for e in candidates if e['id']==candidate_id)
        gear_labels={v:k for k,v in reversed(list(EQUIPMENT.items()))}
        gear=lambda e:', '.join(gear_labels.get(g,g) for g in e['requiredEquipment']) or '맨몸'
        st.write('주동근: '+', '.join(MUSCLE_LABELS.get(m,m) for m in candidate['primaryMuscles']))
        st.caption(f"장비 {gear(original)} → {gear(candidate)} · 난도 {level_label(original['level'])} → {level_label(candidate['level'])}")
        st.markdown(f"[기존 운동 원문]({original['url']}) · [후보 운동 원문]({candidate['url']})")
        st.caption('후보 선정은 서비스 교체 규칙 S1·S2이며 문서가 대체 효과를 보장한 것은 아닙니다.')
        if ask and st.button('교체 전 근거 비교',key=prefix+'-compare'):
            ask([original['id'],candidate_id],f"기존 운동 ID는 {original['id']}, 변경 후보 ID는 {candidate_id}이다. 교체 규칙에 따라 가용 장비·난도·주동근 겹침을 확인했다. 두 운동의 동작 차이를 근거로 비교해줘. 효과 동등성을 단정하지 마.")
        if st.button('이 후보로 교체',key=prefix+'-apply'):
            st.session_state[state_key]=replace_row(rows,index,candidate)
            st.rerun()
