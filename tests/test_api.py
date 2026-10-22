from fastapi.testclient import TestClient
from studio.api import app
from studio.data import load

client=TestClient(app)

def test_frontend_module_mime_ignores_windows_registry_and_old_cache(monkeypatch):
    import mimetypes,re
    monkeypatch.setattr(mimetypes,'guess_type',lambda *args,**kwargs:('text/plain',None))
    response=client.get('/')
    if response.status_code==503:
        import pytest
        pytest.skip('Frontend build not present')
    assert response.headers['content-type'].startswith('text/html')
    assert response.headers['cache-control']=='no-store'
    assets=re.findall(r'(?:src|href)="(/assets/[^"]+)"',response.text)
    assert any(path.endswith('.js') for path in assets)
    for path in assets:
        first=client.get(path)
        expected='text/javascript' if path.endswith('.js') else 'text/css'
        assert first.status_code==200 and first.headers['content-type'].startswith(expected)
        repeated=client.get(path,headers={'If-None-Match':first.headers['etag']})
        assert repeated.status_code==200
        assert repeated.headers['content-type'].startswith(expected)
        assert repeated.headers['cache-control']=='no-store'

def test_api_catalog_real_data_and_no_key_exposure():
    response=client.get('/api/catalog')
    assert response.status_code==200
    exercises=response.json()
    assert len(exercises)==len(load())==506
    assert {e['id'] for e in exercises}=={e['id'] for e in load()}
    assert any(e['level']=='expert' for e in exercises)
    assert all('example' not in e['sourceUrl'] for e in exercises)
    assert all('unsplash' not in url for e in exercises for url in e['imageUrls'])

def test_api_search_uses_primary_muscles_and_all_required_equipment():
    response=client.post('/api/search',json={'level':'beginner','equipments':['dumbbell','bench'],
        'muscles':['middle back'],'availabilityMode':'specified'})
    assert response.status_code==200
    found=response.json()['items'];assert found
    assert all(set(e['requiredEquipment'])<={'dumbbell','bench'} and 'middle back' in e['primaryMuscles'] for e in found)
    response=client.post('/api/search',json={'equipments':[],'availabilityMode':'specified'})
    assert all(not e['requiredEquipment'] for e in response.json()['items'])

def test_api_recommend_lower_body_and_empty_equipment():
    gear=sorted({g for e in load() for g in e['requiredEquipment']})
    response=client.post('/api/recommend',json={'equipments':gear,'bodyPart':'하체','count':6})
    assert response.status_code==200
    result=response.json();assert result['missingMuscles']==[]
    empty=client.post('/api/recommend',json={'equipments':[]}).json()
    byid={e['id']:e for e in load()}
    assert all(not byid[r['exerciseId']]['requiredEquipment'] for r in empty['routineRows'])
    specific=client.post('/api/recommend',json={'equipments':gear,'bodyPart':'abductors'}).json()
    assert specific['routineRows']
    assert all('abductors' in byid[r['exerciseId']]['primaryMuscles'] for r in specific['routineRows'])

def test_api_parse_missing_values_not_fabricated():
    result=client.post('/api/parse',json={'rawText':'One-Arm_Dumbbell_Row\nnot-an-exercise | 3 | 10',
        'equipments':['dumbbell']}).json()
    assert result['parsedRows'][0]['sets'] is None
    assert result['summary'] is None
    assert result['parsedRows'][0]['missingEquipment']==['bench']
    assert len(result['unrecognizedRows'])==1

def test_api_swap_checks_constraints_preserves_values_and_other_rows():
    rows=[{'rowId':'one','exerciseId':'One-Arm_Dumbbell_Row','sets':4,'reps':12},
          {'rowId':'two','exerciseId':'Dumbbell_Bench_Press','sets':2,'reps':8}]
    payload={'rows':rows,'row':rows[0],'equipments':['dumbbell','bench']}
    candidates=client.post('/api/alternatives',json=payload).json();assert candidates
    response=client.post('/api/swap',json=dict(payload,candidateId=candidates[0]['exerciseId']))
    assert response.status_code==200
    swapped=response.json()
    assert swapped['rowId']=='one' and swapped['sets']==4 and swapped['reps']==12
    assert swapped['previousExerciseId']=='One-Arm_Dumbbell_Row'
    assert rows[1]['exerciseId']=='Dumbbell_Bench_Press'
    assert client.post('/api/swap',json=dict(payload,candidateId='Dumbbell_Bench_Press')).status_code==409
    assert client.post('/api/swap',json=dict(payload,equipments=[],candidateId=candidates[0]['exerciseId'])).status_code==409
    assert client.post('/api/alternatives',json=dict(payload,row=dict(rows[0],sets=3))).status_code==409

def test_api_validation_and_summary():
    assert client.post('/api/recommend',json={'count':0}).status_code==422
    assert client.post('/api/answer',json={'exerciseIds':['global'],'question':'비교'}).status_code==404
    response=client.post('/api/summary',json={'rows':[{'rowId':'x','exerciseId':'One-Arm_Dumbbell_Row','sets':3,'reps':10}]}).json()
    assert response['totalSets']==3 and response['estimatedMinutes']==4.5
    assert response['muscleDistribution']['middle back']==3

def test_answer_passes_exact_selection_and_only_used_citations(monkeypatch):
    import studio.collect_docs as collect
    import studio.rag as rag
    seen={}
    class Graph:
        def invoke(self,state):
            seen.update(state)
            return {'answer':'선택한 두 운동의 DB 정보를 비교합니다. [근거 1][근거 2]',
              'sources':[dict(id=str(i),item_id=eid,kind='항목 메타데이터',title=eid,url='https://github.com/yuhonas/free-exercise-db',text='test')
                for i,eid in enumerate(state['ids'])]+[dict(id='unused',item_id='global',kind='논문 원문',title='unused',url='https://example.org',text='not cited')],
              'answer_model':'test-model'}
    monkeypatch.setenv('GMS_KEY','test-not-a-real-key')
    monkeypatch.setattr(collect,'ensure_documents',lambda es,q:{'failures':[]})
    monkeypatch.setattr(rag,'graph',lambda:Graph())
    ids=['One-Arm_Dumbbell_Row','Wide-Grip_Lat_Pulldown']
    response=client.post('/api/answer',json={'exerciseIds':ids,'question':'차이는?'}).json()
    assert seen['ids']==ids
    assert len(response['citedSources'])==2
    assert {s['exerciseId'] for s in response['citedSources']}==set(ids)
