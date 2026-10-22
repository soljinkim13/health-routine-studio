"""내 루틴 편집과 단일 운동 교체. 의료 처방이 아닌 명시적 서비스 규칙."""
from uuid import uuid4
from .data import filter_items,MUSCLE_LABELS


def add_rows(current,incoming):
    """동일 운동의 중복 담기는 건너뛰고 기존 순서와 입력을 보존한다."""
    seen={r['exercise']['id'] for r in current}
    result=list(current)
    for row in incoming:
        if row['exercise']['id'] in seen:continue
        result.append(dict(row,uid=uuid4().hex,sets=row.get('sets') or 3,reps=row.get('reps') or 10))
        seen.add(row['exercise']['id'])
    return result


def alternatives(row,items,available,used_ids=(),level=None,muscles=()):
    original=row['exercise']
    # 원래 운동의 주동근을 유지하되 추천의 세부 부위 조건도 지킨다.
    target=set(original['primaryMuscles'])
    if muscles:target &= set(muscles)
    if not target:return []
    pool=filter_items(items,dict(available=available,excluded=[],levels=[level or original['level']],muscles=sorted(target)))
    pool=[e for e in pool if e['id'] not in set(used_ids)|{original['id']}
          and set(e['requiredEquipment'])<=set(available)]
    pool.sort(key=lambda e:(e['mechanic']!=original['mechanic'],e['force']!=original['force'],e['id']))
    return pool


def replace_row(rows,index,candidate):
    result=list(rows)
    original=rows[index]['exercise']
    result[index]=dict(rows[index],exercise=candidate,
        previous_id=original['id'],previous_name=original['name_ko'],
        reason='교체 규칙 S1: 가용 장비·난도 충족 및 기존 주동근 겹침. S2: 현재 루틴의 중복 운동 제외. 세트·반복·나머지 운동 유지.')
    return result


def distribution(rows):
    """원본 주동근별 운동 수·세트 수. 보조근·근활성 추정은 포함하지 않는다."""
    values={m:{'부위':name,'운동 수':0,'세트 수':0} for m,name in MUSCLE_LABELS.items()}
    for row in rows:
        for muscle in set(row['exercise']['primaryMuscles']):
            if muscle not in values:continue
            values[muscle]['운동 수']+=1
            values[muscle]['세트 수']+=row.get('sets') or 0
    return values
