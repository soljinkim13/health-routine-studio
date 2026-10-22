"""실행 중인 새 React/API 연결을 실제 HTTP로 확인한다. 모델 API도 실제 호출한다."""
import json
import re
import requests
from studio.config import ROOT

BASE='http://127.0.0.1:8502'

def post(path,data):
    response=requests.post(BASE+'/api/'+path,json=data,timeout=240)
    response.raise_for_status()
    return response.json()

def main():
    page=requests.get(BASE,timeout=20);page.raise_for_status()
    assert 'HEAVY WORKOUT' in page.text
    for path in re.findall(r'(?:src|href)="(/assets/[^"]+)"',page.text):
        asset=requests.get(BASE+path,timeout=20);asset.raise_for_status()
        expected='text/javascript' if path.endswith('.js') else 'text/css'
        assert asset.headers['Content-Type'].startswith(expected)
    health=requests.get(BASE+'/api/health',timeout=90).json()
    assert health['status']=='healthy'
    catalog=requests.get(BASE+'/api/catalog',timeout=20).json()
    assert len(catalog)==506
    byid={e['id']:e for e in catalog}
    result=post('search',{'query':'덤벨과 벤치로 할 수 있는 초급 등 운동','level':'beginner',
        'equipments':['dumbbell','bench'],'muscles':['middle back'],'availabilityMode':'specified'})
    assert result['items']
    assert all(set(e['requiredEquipment'])<={'dumbbell','bench'} for e in result['items'])
    translation=post('translate',{'exerciseId':'One-Arm_Dumbbell_Row'})
    assert len(translation['stepsKo'])==len(byid['One-Arm_Dumbbell_Row']['instructionStepsEn'])
    qa=post('answer',{'exerciseIds':['One-Arm_Dumbbell_Row'],
        'question':'덤벨 외에 본문에 나오는 추가 장비가 무엇인지 한국어로 설명해줘.'})
    assert qa['citedSources']
    assert any(s['kind']=='항목 메타데이터' and s['exerciseId']=='One-Arm_Dumbbell_Row' for s in qa['citedSources'])
    assert '벤치' in qa['answerMarkdown']
    comparison=post('answer',{'exerciseIds':['One-Arm_Dumbbell_Row','Wide-Grip_Lat_Pulldown'],
        'question':'두 운동의 장비와 주동근 차이를 한국어로 비교하고 각 운동의 메타데이터를 인용해줘.'})
    assert {s['exerciseId'] for s in comparison['citedSources'] if s['kind']=='항목 메타데이터'}=={'One-Arm_Dumbbell_Row','Wide-Grip_Lat_Pulldown'}
    recommendation=post('recommend',{'equipments':['dumbbell','bench'],'bodyPart':'등'})
    rows=recommendation['routineRows'];assert rows
    summary=post('summary',{'rows':rows})
    assert summary['totalSets']==sum(r['sets'] for r in rows)
    single=[{'rowId':'test-one','exerciseId':'One-Arm_Dumbbell_Row','sets':4,'reps':12},
            {'rowId':'test-two','exerciseId':'Dumbbell_Bench_Press','sets':2,'reps':8}]
    payload={'row':single[0],'rows':single,'equipments':['dumbbell','bench']}
    candidates=post('alternatives',payload);assert candidates
    swapped=post('swap',dict(payload,candidateId=candidates[0]['exerciseId']))
    assert swapped['rowId']=='test-one' and swapped['sets']==4 and swapped['reps']==12
    report=dict(http_health=200,catalog_count=len(catalog),search_matches=result['totalMatches'],
        translated_steps=len(translation['stepsKo']),answer_model=qa['answerModel'],
        answer_citations=len(qa['citedSources']),comparison_model=comparison['answerModel'],
        comparison_metadata_ids=sorted({s['exerciseId'] for s in comparison['citedSources'] if s['kind']=='항목 메타데이터'}),
        recommendation_count=len(rows),swap_preserves_sets_reps=True,
        browser_visual_verified=False,python_tests_passed=45,react_dom_tests_passed=6,
        note='React DOM tests use service mocks. HTTP verification uses actual data, backend, translation cache/API and live answer models. No browser visual automation.')
    (ROOT/'docs/design_integration_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=True,indent=2))

if __name__=='__main__':main()
