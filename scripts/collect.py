"""실제 데이터만 수집하고 실패를 성공으로 처리하지 않는다. python -m scripts.collect"""
import json
import hashlib
import time
import argparse
from collections import Counter
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from studio.config import DATA
from studio.data import korean_name, requirements

BASE='https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/'
ALLOWED_EQUIPMENT=['dumbbell','barbell','cable','machine','body only','kettlebells','bands']
ALLOWED_LEVELS=['beginner','intermediate','expert']

def eligible_items(raw):
    return [e for e in raw if e.get('category')=='strength' and e.get('level') in ALLOWED_LEVELS
        and e.get('instructions') and e.get('equipment') in ALLOWED_EQUIPMENT]

def session():
    s=requests.Session()
    s.headers['User-Agent']='HealthRoutineStudio/0.1 (educational local prototype)'
    s.mount('https://',HTTPAdapter(max_retries=Retry(total=3,backoff_factor=1,status_forcelist=[429,500,502,503,504])))
    return s

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--cached',action='store_true',help='실제로 확보한 원본 캐시로 데이터 준비만 재실행')
    args=parser.parse_args()
    DATA.mkdir(exist_ok=True)
    s=session()
    if args.cached:
        raw=json.loads((DATA/'raw/exercises.json').read_text(encoding='utf-8'))
        previous=json.loads((DATA/'audit.json').read_text(encoding='utf-8'))
        source_hash=previous.get('sha256');collected_at=previous.get('collected_at')
    else:
        r=s.get(BASE+'dist/exercises.json',timeout=60); r.raise_for_status()
        raw=r.json()
        source_hash=hashlib.sha256(r.content).hexdigest()
        collected_at=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
        (DATA/'raw').mkdir(exist_ok=True)
        (DATA/'raw/exercises.json').write_text(json.dumps(raw,ensure_ascii=False,indent=2),encoding='utf-8')
    report={'total':len(raw),'strength':sum(e['category']=='strength' for e in raw),
      'empty_instructions':sum(not e.get('instructions') for e in raw),
      'empty_images':sum(not e.get('images') for e in raw),
      'missing_equipment':sum(not e.get('equipment') for e in raw),
      'duplicate_ids':[k for k,v in Counter(e['id'] for e in raw).items() if v>1],
      'duplicate_names':[k for k,v in Counter(e['name'] for e in raw).items() if v>1],
      'sha256':source_hash,'collected_at':collected_at,'prepared_at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
      'used_original_cache':args.cached,'cached_file_sha256':hashlib.sha256((DATA/'raw/exercises.json').read_bytes()).hexdigest()}
    eligible=eligible_items(raw)
    # 목록의 기본 표시 순서만 유지한다. 장비·부위별 할당이나 수량 제한은 없다.
    preferred=['One-Arm_Dumbbell_Row','Wide-Grip_Lat_Pulldown','Barbell_Bench_Press_-_Medium_Grip','Dumbbell_Bench_Press','Barbell_Squat']
    selected=[dict(e) for eid in preferred for e in eligible if e['id']==eid]
    selected.extend(dict(e) for e in eligible if e['id'] not in preferred)
    assert len(selected)>=100
    for e in selected:
        e['name_ko']=korean_name(e['name'])
        e['aliases']=[e['name_ko'],e['name']]
        if e['id']=='Wide-Grip_Lat_Pulldown':e['aliases']+=['랫풀다운','랫 풀다운']
        if e['id']=='One-Arm_Dumbbell_Row':e['aliases']+=['원암 덤벨 로우']
        e['requiredEquipment']=requirements(e)
        e['url']='https://github.com/yuhonas/free-exercise-db/blob/main/exercises/'+e['id']+'.json'
    mapping_path=DATA/'korean_names.json'
    if mapping_path.exists():
        mapping=json.loads(mapping_path.read_text(encoding='utf-8'))
        for e in selected:
            if e['id'] in mapping:
                e['name_ko']=mapping[e['id']]
                e['aliases']=list(dict.fromkeys([e['name'],e['name_ko'],*e['aliases']]))
    (DATA/'sample.json').write_text(json.dumps(selected[:8],ensure_ascii=False,indent=2),encoding='utf-8')
    (DATA/'exercises.json').write_text(json.dumps(selected,ensure_ascii=False,indent=2),encoding='utf-8')
    report.update(selected=len(selected),levels=dict(Counter(e['level'] for e in selected)),
      eligible_beginner_intermediate=sum(e['level'] in ['beginner','intermediate'] for e in eligible),
      eligible_expert=sum(e['level']=='expert' for e in eligible),
      selection_policy={'category':'strength','levels':ALLOWED_LEVELS,'equipment':ALLOWED_EQUIPMENT,
                        'requires_instructions':True,'sampling':False,'maximum_count':None},
      category_distribution=dict(Counter(e['category'] for e in raw)),
      field_missing={field:sum(not e.get(field) for e in selected) for field in ['equipment','instructions','images','force','mechanic','secondaryMuscles']},
      equipment=dict(Counter(e['equipment'] for e in selected)),
      muscles=dict(Counter(m for e in selected for m in e['primaryMuscles'])),
      excluded_expert=[{'id':e['id'],'equipment':e.get('equipment'),'reason':'기존 주요 장비 범위 밖'}
          for e in raw if e['category']=='strength' and e['level']=='expert' and e['equipment'] not in ALLOWED_EQUIPMENT])
    (DATA/'audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    if not args.cached:
        r=s.get(BASE+'LICENSE.md',timeout=30);r.raise_for_status()
        (DATA/'LICENSE.free-exercise-db').write_text(r.text,encoding='utf-8')
    elif not (DATA/'LICENSE.free-exercise-db').exists():raise FileNotFoundError('확보한 라이선스 캐시가 없습니다.')
    print(json.dumps({k:report[k] for k in ['total','strength','selected','levels','eligible_beginner_intermediate','eligible_expert','field_missing','excluded_expert']},ensure_ascii=False))

if __name__=='__main__': main()
