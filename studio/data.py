import json
import re
from .config import DATA

EQUIPMENT = {'덤벨':'dumbbell','바벨':'barbell','케이블':'cable','머신':'machine',
             '기구':'machine','맨몸':'body only','케틀벨':'kettlebells','밴드':'bands','벤치':'bench',
             '철봉':'pullup bar','의자':'chair','짐볼':'exercise ball','보수볼':'bosu ball','박스':'box'}
MUSCLES = {'등':['lats','middle back','lower back'], '가슴':['chest'], '어깨':['shoulders'],
 '하체':['quadriceps','hamstrings','glutes','calves'], '복근':['abdominals'],
 '이두':['biceps'], '삼두':['triceps'], '종아리':['calves'], '엉덩이':['glutes'],
 '전완':['forearms'],'승모':['traps'],'목':['neck'],'허벅지 안쪽':['adductors'],
 '허벅지 바깥':['abductors'],'허벅지 앞':['quadriceps'],'허벅지 뒤':['hamstrings']}
MUSCLE_LABELS={'abdominals':'복부','abductors':'허벅지 바깥쪽','adductors':'허벅지 안쪽',
 'biceps':'이두근','calves':'종아리','chest':'가슴','forearms':'전완근','glutes':'둔근',
 'hamstrings':'허벅지 뒤쪽','lats':'광배근','lower back':'허리 아래쪽','middle back':'등 중앙',
 'neck':'목','quadriceps':'허벅지 앞쪽','shoulders':'어깨','traps':'승모근','triceps':'삼두근'}
LEVEL_LABELS={'beginner':'초급','intermediate':'중급','expert':'전문가급','advanced':'전문가급'}
LEVEL_PHRASES={
 'beginner':['초급','초보','입문','쉬운','쉽게','처음하는'],
 'intermediate':['중급','적당히어려운','조금어려운','중간난도','보통난도','보통수준','중간정도'],
 'expert':['전문가급','전문가용','고급','상급','고난도','많이어려운','매우어려운','아주어려운']}

def difficulty(q):
    normalized=re.sub(r'\s+','',q)
    matched={level:[phrase for phrase in phrases if phrase in normalized] for level,phrases in LEVEL_PHRASES.items()}
    levels=[level for level,phrases in matched.items() if phrases]
    unclear=len(levels)>1 or (not levels and any(word in normalized for word in ['어려','힘든','빡센','강한']))
    if unclear:return [],'운동 동작의 난도인지, 중량·반복으로 느끼는 힘듦인지 확인이 필요합니다.',True
    if levels:
        level=levels[0]
        return levels,f'“{matched[level][0]}”을 운동 DB의 {LEVEL_LABELS[level]} 분류로 해석했습니다. 개인별 체력·부하·안전을 판단한 결과는 아닙니다.',False
    return [],'운동 난도 조건 없음',False

def level_label(value):
    return LEVEL_LABELS.get(value,'미기재')
WORDS = {'Dumbbell':'덤벨','Barbell':'바벨','Bench':'벤치','Press':'프레스','Row':'로우',
 'Squat':'스쿼트','Deadlift':'데드리프트','Curl':'컬','Cable':'케이블','Seated':'시티드',
 'Standing':'스탠딩','Lying':'라잉','Incline':'인클라인','Decline':'디클라인',
 'One-Arm':'원암','Two-Arm':'투암','Bent Over':'벤트오버','Lat':'랫', 'Pulldown':'풀다운',
 'Pullup':'풀업','Push-Up':'푸시업','Pushups':'푸시업','Triceps':'트라이셉스','Leg':'레그',
 'Raise':'레이즈','Lateral':'래터럴','Front':'프런트','Reverse':'리버스','Flyes':'플라이',
 'Machine':'머신','Calf':'카프','Crunch':'크런치','Hammer':'해머','Wide-Grip':'와이드그립',
 'Close-Grip':'클로즈그립','Smith':'스미스','Extensions':'익스텐션','Extension':'익스텐션'}

def korean_name(name):
    for en, ko in sorted(WORDS.items(), key=lambda x:-len(x[0])):
        name = re.sub(re.escape(en), ko, name, flags=re.I)
    return name

def load():
    return json.loads((DATA/'exercises.json').read_text(encoding='utf-8'))

def search_names(items,query):
    """이름·별칭의 부분 일치 검색. 띄어쓰기와 ID 구분자는 무시한다."""
    def normalize(value):return re.sub(r'[\s_-]+','',value.casefold())
    needle=normalize(query)
    return [e for e in items if any(needle in normalize(str(value)) for value in
        [e['id'],e['name'],e.get('name_ko',''),*e.get('aliases',[])])]

def requirements(e):
    # 필드에 없는 보조 장비를 본문에서 보수적으로 추가한다.
    needed = set([e['equipment']] if e.get('equipment') and e['equipment'] != 'body only' else [])
    text = ' '.join(e['instructions']).lower()
    for term, eq in [('bench','bench'),('cable','cable'),('barbell','barbell'),
                     ('dumbbell','dumbbell'),('pull-up bar','pullup bar'),('machine','machine'),
                     ('chair','chair'),('stability ball','exercise ball'),('exercise ball','exercise ball'),
                     ('bosu','bosu ball'),('box','box')]:
        if term in text:
            needed.add(eq)
    return sorted(needed)

def conditions(q):
    available = {en for ko,en in EQUIPMENT.items() if ko in q or en in q.lower()}
    # 부정 조건은 별도로 처리; 모호한 문장은 UI에서 해석 결과를 확인한다.
    excluded = set()
    for ko,en in EQUIPMENT.items():
        if re.search(re.escape(ko)+r'(?:을|를|은|는|이|가)?\s*(?:사용(?:할)?\s*수\s*)?(?:없이|없|불가|못)',q):
            excluded.add(en)
    available -= excluded
    levels,note,unclear=difficulty(q)
    muscles = {m for ko,ms in MUSCLES.items() if ko in q for m in ms}
    return dict(available=sorted(available), excluded=sorted(excluded), levels=levels, muscles=sorted(muscles),
        difficulty_note=note,needs_clarification=unclear)

def filter_items(items, c):
    return [e for e in items if
        (not c['levels'] or e['level'] in c['levels']) and
        (not c['muscles'] or set(e['primaryMuscles']) & set(c['muscles'])) and
        (not c['available'] or set(e['requiredEquipment']) <= set(c['available'])) and
        not set(e['requiredEquipment']) & set(c['excluded'])]

def meta_text(e):
    value={k:e.get(k) for k in ['id','name','name_ko','aliases','level','equipment',
       'force','mechanic','primaryMuscles','secondaryMuscles']}
    value['serviceRequiredEquipment']=e['requiredEquipment']
    value['provenanceNote']='equipment는 원본 DB의 단일 장비 필드다. serviceRequiredEquipment는 서비스가 설명 원문에서 보완한 장비 목록이며 원본 DB 필드가 아니다.'
    return json.dumps(value,ensure_ascii=False)
