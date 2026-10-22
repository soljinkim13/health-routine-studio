import re
from .data import filter_items

RULE='편집 규칙 R1: 가용 장비가 부족한 운동에만 변경 후보를 제시한다. R2: 주동근이 겹치는 후보 중 동일 난도·mechanic·force 순으로 정렬한다. 의학적 동등성이나 효과 동등성을 뜻하지 않는다.'

BODY_GROUPS={
    '전체':[],
    '상체':['chest','middle back','lats','lower back','shoulders','traps','biceps','triceps','forearms'],
    '하체':['quadriceps','hamstrings','glutes','calves','adductors','abductors'],
    '어깨':['shoulders','traps'],
    '등':['middle back','lats','lower back'],
    '가슴':['chest'],
    '팔':['biceps','triceps','forearms'],
    '복부':['abdominals'],
}

RECOMMEND_RULE='추천 규칙 P1: 가용 장비·난도·선택 부위를 먼저 필터링한다. P2: 넓은 부위에서는 조건에 맞는 세부 주동근을 번갈아 선택하며 후보가 적은 부위를 먼저 포함한다. 같은 부위에서는 복합 동작을 먼저 고른다. 이는 서비스 편집 규칙이며 ACSM이 지정한 종목·순서가 아니다.'

def recommend(items,available,level,muscles,count=5,sets=3,reps=10):
    """사용자가 확인한 조건과 세트·반복으로 1회 루틴 초안을 구성한다."""
    pool=filter_items(items,dict(available=available,excluded=[],levels=[level],muscles=muscles))
    pool=[e for e in pool if set(e['requiredEquipment'])<=set(available)]
    rows=[]
    targets=set(muscles) if muscles else {m for e in pool for m in e['primaryMuscles']}
    coverage={m:0 for m in targets}
    for _ in range(min(count,len(pool))):
        remaining={m:sum(m in e['primaryMuscles'] for e in pool) for m in targets}
        available_targets=[m for m in targets if remaining[m]]
        if not available_targets:break
        target=min(available_targets,key=lambda m:(coverage[m],remaining[m],m))
        candidates=[e for e in pool if target in e['primaryMuscles']]
        candidates.sort(key=lambda e:(sum(coverage.get(m,0) for m in e['primaryMuscles']),e['mechanic']!='compound',e['id']))
        e=candidates[0];pool.remove(e)
        for muscle in set(e['primaryMuscles'])&targets:coverage[muscle]+=1
        from .data import MUSCLE_LABELS
        rows.append({'exercise':e,'sets':sets,'reps':reps,'reason':'가용 장비·난도·부위 조건 충족. '+MUSCLE_LABELS.get(target,target)+' 배분 순서에 따라 선택.'})
    return rows

def parse_routine(text,items):
    rows=[];unknown=[]
    for line in text.splitlines():
        if not line.strip():continue
        # 정확한 ID·영문명·등록 별칭만 연결하고 모호한 일치는 채택하지 않는다.
        name,*rest=line.split('|')
        matches=[e for e in items if name.strip().casefold() in
            [str(x).casefold() for x in [e['id'],e['name'],*e['aliases']]]]
        try:
            sets=int(rest[0]) if rest else None
            reps=int(rest[1]) if len(rest)>1 else None
            if sets is not None and not 1<=sets<=50:raise ValueError()
            if reps is not None and not 1<=reps<=200:raise ValueError()
        except ValueError:unknown.append(line+' (세트/반복 범위 확인)');continue
        if len(matches)!=1:unknown.append(line);continue
        rows.append({'exercise':matches[0],'sets':sets,'reps':reps})
    return rows,unknown

def edit(rows,items,available):
    output=[]
    for row in rows:
        e=row['exercise'];missing=set(e['requiredEquipment'])-set(available)
        candidates=[]
        if missing:
            pool=filter_items(items,dict(available=available,excluded=[],levels=[],muscles=e['primaryMuscles']))
            pool=[c for c in pool if c['id']!=e['id'] and set(c['requiredEquipment'])<=set(available)]
            pool.sort(key=lambda c:(c['level']!=e['level'],c['mechanic']!=e['mechanic'],c['force']!=e['force'],c['id']))
            candidates=pool[:3]
        output.append(dict(row,missing=sorted(missing),candidates=candidates,status='변경 후보' if missing else '유지'))
    return output

def totals(rows,seconds_per_rep=3,rest=90,transition=60):
    if not rows or any(r['sets'] is None or r['reps'] is None for r in rows):return None
    sets=sum(r['sets'] for r in rows)
    seconds=sum(r['sets']*r['reps']*seconds_per_rep+max(r['sets']-1,0)*rest for r in rows)
    seconds+=max(len(rows)-1,0)*transition
    return {'sets':sets,'minutes':round(seconds/60,1)}
