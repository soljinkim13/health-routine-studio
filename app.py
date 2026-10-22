"""실습의 선택→대화→인용 표시 흐름을 운동 서비스로 구현한다."""
import os
import streamlit as st
from studio.config import DATA
from studio.data import load, conditions, filter_items, EQUIPMENT, level_label, MUSCLE_LABELS,search_names
from studio.store import collections, vectors
from studio.rag import graph,cited_sources,extractive_answer
from studio.collect_docs import ensure_documents,ensure_item_document
from studio.routine import parse_routine,edit,totals,RULE,recommend,RECOMMEND_RULE,BODY_GROUPS
from studio.translate import instructions_ko
from studio.workbench import add_rows
from studio.routine_ui import show_distribution,swap_controls

st.set_page_config(page_title='헬스 루틴 편집실',page_icon='🏋️',layout='wide')
st.markdown('''<style>.stApp{background:#f7f8f6}h1,h2,h3{color:#173c35}div[data-testid="stVerticalBlockBorderWrapper"]{background:white;border-radius:16px}div.stButton>button[kind="primary"]{background:#18775d;border:none}</style>''',unsafe_allow_html=True)
st.title('🏋️ 헬스 루틴 편집실')
st.caption('운동을 찾고 · 차이를 비교하고 · 근거를 보고 루틴을 편집하세요')
with st.expander('이 시스템은 어떤 데이터로 무엇을 하나요?'):
    st.write('RAG1 · 운동 후보 탐색: 정적 운동 메타데이터 506건에서 장비·난도·부위를 코드로 필터링하고 의미 검색으로 정렬합니다. 이 단계는 답변 생성보다 운동 선택을 위한 검색 단계입니다.')
    st.write('RAG2 · 근거 기반 설명: 질문 시 선택 운동의 수행 방법 원문과 필요한 공식 구성 원칙 자료를 수집·청킹·색인한 뒤, 선택 운동 메타데이터와 함께 검색하여 한국어 답변과 실제 인용 근거를 만듭니다.')
    st.write('운동 DB의 이름·장비·난도·근육 정보로 조건에 맞는 운동을 찾습니다. 운동을 선택해 질문하면 해당 운동의 수행 방법 원문을 수집합니다. 빈도·운동량 등 구성 원칙이 필요한 질문에는 ACSM 공식 설명과 논문을 함께 찾습니다. 이 근거로 동작을 설명하고 두 운동을 비교하며, 정해진 편집 규칙으로 루틴의 변경 후보를 보여줍니다.')
    st.caption('운동 찾기 → 운동 선택 → 질문에 맞는 외부 원문 수집 → 근거 검색 → 설명·비교·루틴 후보 → 인용한 원문 확인')

if not (DATA/'exercises.json').exists():
    st.warning('운동 데이터가 없습니다. python -m scripts.collect 를 실행하세요.');st.stop()
items=load();byid={e['id']:e for e in items}
try:
    meta,docs=collections()
    counts=(meta.count(),docs.count())
except Exception:
    st.warning('색인을 열 수 없습니다. 다른 앱·색인 스크립트가 실행 중이면 먼저 종료하세요. 색인 설정을 바꿨다면 앱 종료 후 python -m scripts.reindex 를 실행하세요.');st.stop()
st.sidebar.title('편집실 현황')
st.sidebar.metric('운동 데이터',len(items));st.sidebar.caption(f'메타데이터 {counts[0]} · 문서 청크 {counts[1]}')
if not meta.count():
    st.warning('색인이 없습니다. python -m scripts.index 를 먼저 실행하세요.');st.stop()
if counts[0]!=len(items) or set(meta.get()['ids'])!=set(byid):
    st.warning('운동 데이터와 검색 색인이 일치하지 않습니다. 앱을 종료하고 python -m scripts.reindex 를 실행하세요.');st.stop()
if not os.getenv('GMS_KEY'):st.warning('GMS_KEY가 없습니다. .env에 설정하면 문서 기반 질의응답을 사용할 수 있습니다.')
mode=st.sidebar.radio('답변 방식',['원문 확인 (키 불필요)','문서 기반 AI 답변'],index=1 if os.getenv('GMS_KEY') else 0)
if 'histories' not in st.session_state:st.session_state.histories={}
if 'selected' not in st.session_state:st.session_state.selected=items[0]['id']
if 'my_routine' not in st.session_state:st.session_state.my_routine=[]

def label(e):return e['name_ko']+' / '+e['name']
def exercise_photo(path,width='stretch'):
    url='https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/exercises/'+path
    st.image(url,width=width,link=url)
def muscles_ko(values):return ', '.join(MUSCLE_LABELS.get(v,v) for v in values) or '미기재'
def equipment_ko(value):return next((k for k,v in EQUIPMENT.items() if v==value),value or '미기재')
def select_exercise(eid):
    st.session_state.selected=eid
    st.session_state.detail_search=''
    st.session_state.main_tab='02 운동 상세 · 질문'

def add_to_routine(incoming):
    before=len(st.session_state.my_routine)
    st.session_state.my_routine=add_rows(st.session_state.my_routine,incoming)
    added=len(st.session_state.my_routine)-before
    st.session_state.routine_notice=f'{added}개 운동을 담았습니다.' if added else '이미 내 루틴에 담긴 운동입니다.'

def move_row(uid,direction):
    rows=st.session_state.my_routine
    index=next(i for i,r in enumerate(rows) if r['uid']==uid)
    other=index+direction
    if 0<=other<len(rows):rows[index],rows[other]=rows[other],rows[index]

def remove_row(uid):
    st.session_state.my_routine=[r for r in st.session_state.my_routine if r['uid']!=uid]

def open_my_routine():st.session_state.main_tab='06 내 루틴'

st.sidebar.metric('내 루틴',f'{len(st.session_state.my_routine)}개 운동')
st.sidebar.button('내 루틴 열기',on_click=open_my_routine)
if st.session_state.get('routine_notice'):st.sidebar.success(st.session_state.routine_notice)
def sources(answer,src):
    used=cited_sources(answer,src)
    if not used:st.caption('답변에 인용된 근거가 없습니다.');return
    with st.expander(f'실제로 인용한 근거 {len(used)}건'):
        for n,d in used:
            st.markdown(f"**[근거 {n}] {d['kind']} · {d['title']}** · [원문]({d['url']})")
            st.text(d['text'])

def ask(ids,q,history=None):
    if mode=='원문 확인 (키 불필요)':
        try:
            with st.spinner('선택 운동의 외부 원문 수집 및 색인 중…'):
                for eid in ids:ensure_item_document(byid[eid])
                result=extractive_answer(ids,q)
            st.markdown(result['answer']);sources(result['answer'],result['sources'])
            return result
        except Exception:
            st.error('운동 원문을 확보하지 못했습니다. 네트워크를 확인하세요.');return None
    if not os.getenv('GMS_KEY'):st.warning('.env의 GMS_KEY를 설정해 주세요.');return None
    try:
        with st.status('운동 원문 확인 · 관련 문서 검색 및 선별 중…',expanded=False) as status:
            log=ensure_documents([byid[i] for i in ids],q)
            for failure in log['failures']:st.warning(failure)
            status.update(label='문서 확보 완료 · 근거 검색 및 답변 생성 중…')
            result=graph().invoke({'ids':ids,'question':q,'history':history or []})
            status.update(label='답변 생성 완료',state='complete')
        st.markdown(result['answer']);sources(result['answer'],result['sources'])
        return result
    except Exception:
        st.error('처리하지 못했습니다. API 연결·모델 설정과 색인 상태를 확인하세요.');return None

tab_names=['01 운동 찾기','02 운동 상세 · 질문','03 운동 비교','04 루틴 수정','05 루틴 추천','06 내 루틴']
find,detail,compare,routine,recommend_tab,my_tab=st.tabs(tab_names,key='main_tab',default=tab_names[0],on_change='rerun')
with find:
    q=st.text_input('운동 조건','덤벨과 벤치로 할 수 있는 초급 등 운동')
    c=conditions(q)
    st.caption(f"해석한 조건 · 장비 {c['available'] or '제한 없음'} / 제외 {c['excluded'] or '없음'} / 난도 {c['levels'] or '제한 없음'} / 근육 {c['muscles'] or '제한 없음'}")
    st.caption('인식한 장비는 가용 장비 전체로 처리합니다. 추가 장비가 필요한 운동은 제외합니다. 해석되지 않은 조건은 아래 확인란에서 검토하세요.')
    st.caption(c['difficulty_note'])
    choices=['자동 해석','제한 없음','초급','중급','전문가급']
    chosen=st.selectbox('난도 직접 확인',choices,key='difficulty_override')
    if chosen!='자동 해석':
        c['levels']={'제한 없음':[],'초급':['beginner'],'중급':['intermediate'],'전문가급':['expert']}[chosen]
        c['needs_clarification']=False
    if c['needs_clarification']:st.warning('“힘든 운동” 같은 표현은 기준이 모호합니다. 위에서 초급·중급·전문가급을 직접 선택해 주세요.')
    if c['levels']==['expert']:st.info('전문가급(expert) 운동을 검색합니다. 원본의 난도 분류이며 개인의 적합성·안전을 판단한 결과는 아닙니다.')
    available=st.multiselect('가용 장비 확인 (비우면 제한 없음)',list(dict.fromkeys(EQUIPMENT.values())),default=c['available'])
    c['available']=available
    muscle_options=sorted({m for e in items for m in e['primaryMuscles']})
    c['muscles']=st.multiselect('주동근 확인 (비우면 제한 없음)',muscle_options,
        default=c['muscles'],format_func=lambda value:MUSCLE_LABELS.get(value,value))
    if st.button('조건으로 찾기',type='primary',disabled=c['needs_clarification']):
        results=filter_items(items,c)
        if results:
            with st.spinner('운동 설명 의미 검색 중…'):
                rank=meta.query(query_embeddings=vectors([q]),n_results=meta.count())['ids'][0]
                order={eid:i for i,eid in enumerate(rank)}
                results.sort(key=lambda e:order.get(e['id'],999))
        st.session_state.results=[e['id'] for e in results]
        st.session_state.result_query=(q,c)
    result_ids=st.session_state.get('results',[]) if st.session_state.get('result_query')==(q,c) else []
    if not result_ids:st.caption('검색 결과가 없습니다. 조건을 조정하거나 찾기 버튼을 눌러주세요.')
    st.caption(f'{len(result_ids)}개 일치 · 최대 24개 카드 표시')
    cols=st.columns(3)
    for i,eid in enumerate(result_ids[:24]):
        e=byid[eid]
        with cols[i%3],st.container(border=True):
            if e['images']:exercise_photo(e['images'][0])
            else:st.caption('사진 미제공')
            st.markdown('**'+e['name_ko']+'**');st.caption(e['name'])
            st.write('주동근: '+muscles_ko(e['primaryMuscles']))
            st.caption(f"장비: {', '.join(equipment_ko(v) for v in e['requiredEquipment']) or '맨몸'} · 난도: {level_label(e['level'])}")
            st.button('이 운동 선택',key=eid,on_click=select_exercise,args=(eid,))
            st.button('내 루틴에 담기',key='add-find-'+eid,on_click=add_to_routine,args=([{'exercise':e,'sets':3,'reps':10}],))
with detail:
    detail_query=st.text_input('운동 이름 검색',key='detail_search',placeholder='한국어·영문 이름 또는 별칭 입력 (예: 덤벨 로우)')
    matching=[e['id'] for e in search_names(items,detail_query)]
    if not matching:st.warning('검색된 운동이 없습니다. 검색어를 바꿔주세요. 아래에는 기존 선택 운동을 유지합니다.')
    else:st.caption(f'검색 결과 {len(matching)}개 · 아래에서 운동을 선택하세요.')
    choices=matching or [st.session_state.selected]
    eid=st.selectbox('질문할 운동',choices,index=choices.index(st.session_state.selected) if st.session_state.selected in choices else 0,format_func=lambda x:label(byid[x]),disabled=not matching)
    e=byid[eid];st.subheader(label(e))
    st.button('내 루틴에 담기',key='add-detail',on_click=add_to_routine,args=([{'exercise':e,'sets':3,'reps':10}],))
    if e['images']:
        photo_columns=st.columns(min(2,len(e['images'])))
        for i,img in enumerate(e['images'][:2]):
            with photo_columns[i]:exercise_photo(img,width=300)
        st.caption('사진을 누르면 원본 크기로 열립니다.')
    else:st.caption('이 운동은 제공된 사진이 없습니다.')
    translation_path=DATA/'translations'/(eid+'.json')
    if 'translated_'+eid not in st.session_state and translation_path.exists():
        st.session_state['translated_'+eid]=instructions_ko(e)
    st.write('주동근: '+muscles_ko(e['primaryMuscles'])+' · 보조근: '+muscles_ko(e['secondaryMuscles']))
    st.caption('한국어 수행 설명은 영어 원문을 번역한 자료이며, 새 운동 처방이 아닙니다.')
    if st.button('한국어 수행 설명 보기',disabled=not os.getenv('GMS_KEY')):
        try:
            with st.spinner('원문을 한국어로 번역 중…'):
                st.session_state['translated_'+eid]=instructions_ko(e)
        except Exception:st.warning('한국어 설명을 불러오지 못했습니다. API 설정을 확인하고 다시 시도하세요.')
    for step,text_ko in enumerate(st.session_state.get('translated_'+eid,[]),1):
        st.write(f'{step}. {text_ko}')
    st.caption(f"ID: {eid}")
    st.caption(f"DB 장비: {equipment_ko(e['equipment'])} / 본문 확인 장비: {', '.join(equipment_ko(v) for v in e['requiredEquipment']) or '맨몸'} · 난도: {level_label(e['level'])} (개인 안전 판정 아님)")
    with st.expander('수행 방법 영어 원문'):
        st.markdown('\n\n'.join(f'{i}. {t}' for i,t in enumerate(e['instructions'],1)))
        st.markdown(f"[운동 원문]({e['url']})")
    history=st.session_state.histories.setdefault(eid,[])
    if st.button('이 운동 대화 지우기',help='현재 선택한 운동의 질문·답변 기록만 지웁니다. 다른 운동의 기록은 유지됩니다.',disabled=not history):history.clear();st.rerun()
    for m in history:
        with st.chat_message(m['role']):
            st.markdown(m['content'])
            if m['role']=='assistant':sources(m['content'],m['sources'])
    q=st.chat_input('수행 방법·장비·근육에 대해 질문하세요')
    if q:
        with st.chat_message('user'):st.write(q)
        with st.chat_message('assistant'):result=ask([eid],q,history)
        if result:history.extend([{'role':'user','content':q},{'role':'assistant','content':result['answer'],'sources':result['sources']}])
with compare:
    left=st.selectbox('운동 A',list(byid),format_func=lambda x:label(byid[x]),key='a')
    right=st.selectbox('운동 B',list(byid),index=1,format_func=lambda x:label(byid[x]),key='b')
    st.table([{'운동':label(byid[x]),'주동근':', '.join(byid[x]['primaryMuscles']),'DB 장비':byid[x]['equipment'],
       '본문 포함 장비':', '.join(byid[x]['requiredEquipment']),'난도':level_label(byid[x]['level']),'동작 유형':byid[x]['mechanic'] or '미기재'} for x in [left,right]])
    st.caption('위 표는 DB 필드를 코드로 비교한 결과입니다.')
    if st.button('근거와 함께 차이 설명',disabled=left==right):
        ask([left,right],'두 운동의 수행 방법, 장비, 주동근과 보조근의 차이를 비교해줘. 미기재 정보를 추측하지 말고 각 운동의 근거를 인용해줘.')
with routine:
    st.caption('운동 ID 또는 정확한 이름 | 세트 수 | 반복 수. 한 줄에 한 운동. 횟수를 생략하면 시간을 계산하지 않습니다.')
    text=st.text_area('기존 루틴',value='One-Arm_Dumbbell_Row | 3 | 10\nWide-Grip_Lat_Pulldown | 3 | 10')
    avail=st.multiselect('사용할 수 있는 장비',list(dict.fromkeys(EQUIPMENT.values())),default=['dumbbell','bench'],key='routine_equipment')
    rep_time=st.number_input('반복 1회 가정 (초)',1,20,3)
    rest=st.number_input('세트 사이 휴식 가정 (초)',0,600,90)
    transition=st.number_input('운동 전환 가정 (초)',0,600,60)
    rows,unknown=parse_routine(text,items)
    if rows:st.button('확인된 운동을 내 루틴에 담기',key='add-parsed',on_click=add_to_routine,args=(rows,))
    if unknown:st.warning('확인할 입력: '+' / '.join(unknown))
    total=totals(rows,rep_time,rest,transition)
    if total:st.metric('확인된 입력의 총 세트 / 예상 시간',f"{total['sets']}세트 / {total['minutes']}분")
    st.caption('예상 시간은 준비운동·편측 추가 수행·대기시간을 포함하지 않습니다.')
    st.write(RULE)
    for row_index,r in enumerate(edit(rows,items,avail)):
        e=r['exercise']
        with st.container(border=True):
            st.markdown(f"**{r['status']} · {label(e)}**")
            st.markdown(f"[기존 운동 근거]({e['url']}) · 부족 장비: {', '.join(r['missing']) or '없음'}")
            if r['missing'] and not r['candidates']:st.warning('조건을 만족하는 후보가 없습니다. 장비·대상 부위를 추가로 확인하세요.')
            for candidate in r['candidates']:
                st.markdown(f"후보: **{label(candidate)}** · [원문]({candidate['url']})")
                st.caption(f"R2 적용: 주동근 겹침. 장비 {e['equipment']} → {candidate['equipment']}, 난도 {level_label(e['level'])} → {level_label(candidate['level'])}, 동작 {e['mechanic'] or '미기재'} → {candidate['mechanic'] or '미기재'}")
                if st.button('이 후보와 문서 비교',key='routine-'+str(row_index)+e['id']+candidate['id']):
                    ask([e['id'],candidate['id']],f"기존 운동 ID는 {e['id']}, 변경 후보 ID는 {candidate['id']}이다. 코드로 R1 가용장비와 R2 주동근 겹침을 확인한 후보이다. 두 운동의 차이를 문서로 설명하고 세트·반복·휴식은 사용자 확인이 필요함을 알려줘. 편집 규칙은 서비스 규칙이다. "+RULE)
    st.caption('추가 확인: 정확한 장비와 보조 장비, 루틴 목적, 편측 수행 여부, 운동 경험. 통증이 있다면 전문가에게 확인하세요.')

with recommend_tab:
    st.subheader('조건에 맞는 1회 루틴 추천')
    st.caption('장비·운동 난도·부위로 구성하는 초안입니다. 세트·반복·휴식은 사용자가 정하는 가정이며 개인별 최적 처방이 아닙니다.')
    gear=st.multiselect('추천에 사용할 장비',list(dict.fromkeys(EQUIPMENT.values())),default=['dumbbell','bench','body only'],format_func=equipment_ko)
    difficulty_value=st.selectbox('추천 운동 난도',['beginner','intermediate','expert'],format_func=level_label)
    target_options={**BODY_GROUPS}
    for muscle,name in MUSCLE_LABELS.items():
        if name not in target_options:target_options[name]=[muscle]
    target_name=st.selectbox('추천 부위',list(target_options))
    target=target_options[target_name]
    if len(target)>1:st.caption('포함 부위: '+muscles_ko(target)+' · 조건에 맞는 부위를 번갈아 추천합니다.')
    elif target:st.caption(muscles_ko(target)+'을 주동근으로 포함한 운동만 추천합니다.')
    count=st.number_input('운동 수',1,10,5)
    sets=st.number_input('운동당 세트 수',1,10,3)
    reps=st.number_input('세트당 반복 수',1,50,10)
    st.write(RECOMMEND_RULE)
    if st.button('루틴 추천하기',type='primary'):
        st.session_state.recommendation=recommend(items,gear,difficulty_value,target,int(count),int(sets),int(reps))
        st.session_state.recommendation_scope=(target_name,target)
        st.session_state.recommendation_constraints={'gear':list(gear),'level':difficulty_value,'muscles':list(target)}
    rows=st.session_state.get('recommendation',[])
    if 'recommendation' in st.session_state:
        if not rows:st.warning('조건을 만족하는 운동이 없습니다. 장비·난도·부위를 조정하세요.')
        else:
            scope,requested=st.session_state.get('recommendation_scope',('전체',[]))
            st.write('추천 기준 부위: '+scope)
            covered={m for row in rows for m in row['exercise']['primaryMuscles']}
            missing=set(requested)-covered
            if missing:st.caption('이번 구성에 포함되지 않은 부위: '+muscles_ko(sorted(missing))+' (가용 장비·난도·운동 수에 따라 모든 세부 부위를 포함하지 못할 수 있습니다.)')
            total=totals(rows)
            st.info(f"{len(rows)}개 운동 · {total['sets']}세트 · 예상 {total['minutes']}분 (1회 3초·세트 사이 90초·운동 전환 60초 가정)")
            st.caption('준비운동·편측 추가 수행·대기시간 제외. 요청 수보다 적으면 조건에 맞는 후보가 부족한 것입니다.')
            st.button('추천 루틴 전체 담기',on_click=add_to_routine,args=(rows,))
            show_distribution(rows,'recommendation',requested)
            constraints=st.session_state.get('recommendation_constraints',{'gear':gear,'level':difficulty_value,'muscles':target})
            for i,row in enumerate(rows,1):
                exercise=row['exercise']
                with st.container(border=True):
                    st.markdown(f"**{i}. {label(exercise)} · {row['sets']}세트 × {row['reps']}회**")
                    st.write('주동근: '+muscles_ko(exercise['primaryMuscles']))
                    st.caption(row['reason'])
                    st.markdown(f"[운동 정보 근거]({exercise['url']})")
                    st.button('수행 방법·근거 확인',key='recommend-'+exercise['id'],on_click=select_exercise,args=(exercise['id'],))
                    st.button('내 루틴에 담기',key='add-recommend-'+exercise['id'],on_click=add_to_routine,args=([row],))
                    if row.get('previous_id'):st.caption('변경 전: '+row['previous_name']+' → 현재 운동 (세트·반복 유지)')
                    swap_controls(rows,i-1,items,constraints['gear'],'recommendation','rec-swap-'+str(i)+'-'+exercise['id'],constraints['level'],constraints['muscles'],ask)
            st.download_button('루틴 텍스트 저장','\n'.join(f"{r['exercise']['id']} | {r['sets']} | {r['reps']}" for r in rows),file_name='routine.txt')
            if st.button('추천 운동과 구성 원칙을 근거로 설명'):
                ask([r['exercise']['id'] for r in rows],'이 운동들로 구성한 1회 루틴의 동작과 운동량·빈도 구성 원칙을 한국어로 설명해줘. 종목과 배치는 서비스 규칙이고 세트·반복은 사용자 가정이다. ACSM이 이 루틴을 직접 지정했다고 말하지 마. '+RECOMMEND_RULE)

with my_tab:
    st.subheader('내 루틴 편집')
    st.caption('운동 찾기·상세·추천에서 담은 운동을 모읍니다. 같은 운동은 한 번만 담기며 현재 접속 세션에서 유지됩니다.')
    my_rows=st.session_state.my_routine
    if not my_rows:st.info('아직 담은 운동이 없습니다. 운동 상세나 추천 결과에서 “내 루틴에 담기”를 눌러주세요.')
    else:
        my_gear=st.multiselect('내 루틴 교체에 사용할 장비',list(dict.fromkeys(EQUIPMENT.values())),
            default=sorted({g for r in my_rows for g in r['exercise']['requiredEquipment']}),format_func=equipment_ko,key='my_gear')
        st.caption('교체는 기존 운동과 같은 난도·겹치는 주동근을 기준으로 합니다. 가용 장비는 위에서 확인하세요.')
        for i,row in enumerate(my_rows):
            exercise=row['exercise'];uid=row['uid']
            with st.container(border=True):
                st.markdown(f"**{i+1}. {label(exercise)}**")
                st.write('주동근: '+muscles_ko(exercise['primaryMuscles']))
                first,second=st.columns(2)
                with first:row['sets']=int(st.number_input('세트 수',1,50,int(row['sets']),key='sets-'+uid))
                with second:row['reps']=int(st.number_input('반복 수',1,200,int(row['reps']),key='reps-'+uid))
                up,down,delete=st.columns(3)
                with up:st.button('위로',key='up-'+uid,on_click=move_row,args=(uid,-1),disabled=i==0)
                with down:st.button('아래로',key='down-'+uid,on_click=move_row,args=(uid,1),disabled=i==len(my_rows)-1)
                with delete:st.button('삭제',key='delete-'+uid,on_click=remove_row,args=(uid,))
                st.markdown(f"[운동 정보 근거]({exercise['url']})")
                if row.get('previous_id'):
                    st.caption('변경 전: '+row['previous_name']+' → '+exercise['name_ko'])
                    st.caption(row['reason'])
                swap_controls(my_rows,i,items,my_gear,'my_routine','my-swap-'+uid+'-'+exercise['id'],ask=ask)
        total=totals(my_rows)
        st.metric('내 루틴 총 세트 / 예상 시간',f"{total['sets']}세트 / {total['minutes']}분")
        st.caption('반복 1회 3초·세트 사이 휴식 90초·운동 전환 60초 가정. 준비운동·편측 추가 수행·대기시간 제외.')
        show_distribution(my_rows,'my_routine')
        st.download_button('내 루틴 텍스트 저장','\n'.join(f"{r['exercise']['id']} | {r['sets']} | {r['reps']}" for r in my_rows),file_name='my_routine.txt')
