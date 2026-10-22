"""React 화면과 기존 RAG/편집 규칙을 연결하는 단일 프로세스 로컬 API."""
import os
from functools import lru_cache,wraps
from threading import RLock
from typing import Literal
from uuid import uuid4
from pathlib import Path
from fastapi import FastAPI,HTTPException
from fastapi.responses import FileResponse,JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,ConfigDict,Field
from .config import ROOT
from .data import load,conditions,filter_items
from .routine import recommend,parse_routine,edit,totals,BODY_GROUPS
from .workbench import alternatives,distribution

app=FastAPI(title='헬스 루틴 편집실',docs_url=None,redoc_url=None)
backend_lock=RLock()

class Input(BaseModel):
    model_config=ConfigDict(extra='forbid')

class Query(Input):
    query:str=Field(default='',max_length=4000)

class Search(Input):
    query:str=Field(default='',max_length=4000)
    level:Literal['','beginner','intermediate','expert']=''
    equipments:list[str]=Field(default_factory=list,max_length=30)
    excluded:list[str]=Field(default_factory=list,max_length=30)
    muscles:list[str]=Field(default_factory=list,max_length=30)
    availabilityMode:Literal['unrestricted','specified']='unrestricted'

class ExerciseInput(Input):
    exerciseId:str

class Message(Input):
    role:Literal['user','assistant']
    content:str=Field(max_length=15000)

class Question(Input):
    exerciseIds:list[str]=Field(min_length=1,max_length=10)
    question:str=Field(min_length=1,max_length=8000)
    history:list[Message]=Field(default_factory=list,max_length=8)
    mode:Literal['ai','original']='ai'

class Parse(Input):
    rawText:str=Field(max_length=20000)
    equipments:list[str]=Field(default_factory=list,max_length=30)

class Recommend(Input):
    equipments:list[str]=Field(default_factory=list,max_length=30)
    level:Literal['beginner','intermediate','expert']='beginner'
    bodyPart:str='전체'
    count:int=Field(default=5,ge=1,le=10,strict=True)
    sets:int=Field(default=3,ge=1,le=10,strict=True)
    reps:int=Field(default=10,ge=1,le=50,strict=True)

class Row(Input):
    rowId:str=Field(min_length=1,max_length=150)
    exerciseId:str
    sets:int=Field(ge=1,le=50,strict=True)
    reps:int=Field(ge=1,le=200,strict=True)
    reason:str=''
    previousExerciseId:str|None=None

class Rows(Input):
    rows:list[Row]=Field(max_length=100)

class Swap(Rows):
    row:Row
    equipments:list[str]=Field(default_factory=list,max_length=30)
    muscles:list[str]=Field(default_factory=list,max_length=30)
    candidateId:str|None=None

@lru_cache(maxsize=1)
def catalog():
    return {e['id']:e for e in load()}

def item(eid):
    e=catalog().get(eid)
    if not e:raise HTTPException(404,'운동을 확인할 수 없습니다.')
    return e

def dto(e):
    return dict(id=e['id'],nameEn=e['name'],nameKo=e['name_ko'],aliases=e['aliases'],level=e['level'],
        equipment=e['equipment'],requiredEquipment=e['requiredEquipment'],primaryMuscles=e['primaryMuscles'],
        secondaryMuscles=e['secondaryMuscles'],force=e['force'],mechanic=e['mechanic'],
        instructionStepsEn=e['instructions'],sourceUrl=e['url'],
        imageUrls=['https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/exercises/'+p for p in e['images']])

def row_dto(row):
    return dict(rowId=uuid4().hex,exerciseId=row['exercise']['id'],sets=row['sets'],reps=row['reps'],reason=row.get('reason',''))

def internal_rows(rows):
    if len({r.rowId for r in rows})!=len(rows):raise HTTPException(422,'루틴 행 ID가 중복되었습니다.')
    if len({r.exerciseId for r in rows})!=len(rows):raise HTTPException(422,'같은 운동이 루틴에 중복되었습니다.')
    return [dict(exercise=item(r.exerciseId),sets=r.sets,reps=r.reps) for r in rows]

def serialize(fn):
    @wraps(fn)
    def wrapped(*args,**kwargs):
        with backend_lock:return fn(*args,**kwargs)
    return wrapped

@app.exception_handler(Exception)
async def safe_error(request,exc):
    return JSONResponse(status_code=503,content={'detail':'처리하지 못했습니다. API 연결·색인·네트워크 상태를 확인하고 다시 시도하세요.'})

@app.get('/api/health')
@serialize
def health():
    from .store import collections
    status={'totalCatalogSize':len(catalog()),'keyStatus':'active' if os.getenv('GMS_KEY') else 'missing',
        'metadataCount':0,'documentChunkCount':0,'status':'unavailable'}
    try:
        meta,docs=collections()
        status.update(metadataCount=meta.count(),documentChunkCount=docs.count())
        status['status']='healthy' if set(meta.get()['ids'])==set(catalog()) else 'index_mismatch'
    except Exception:pass
    return status

@app.get('/api/catalog')
def get_catalog():return [dto(e) for e in catalog().values()]

@app.post('/api/conditions')
def resolve(request:Query):
    c=conditions(request.query)
    return dict(parsedLevel=c['levels'][0] if c['levels'] else '',parsedEquipments=c['available'],
        parsedMuscles=c['muscles'],excluded=c['excluded'],needsUserConfirmation=c['needs_clarification'],difficultyNote=c['difficulty_note'])

@app.post('/api/search')
@serialize
def search(request:Search):
    results=filter_items(list(catalog().values()),dict(available=request.equipments if request.availabilityMode=='specified' else [],
        excluded=request.excluded,levels=[request.level] if request.level else [],muscles=request.muscles))
    if request.availabilityMode=='specified':results=[e for e in results if set(e['requiredEquipment'])<=set(request.equipments)]
    if results and request.query.strip():
        from .store import collections,vectors
        meta,_=collections()
        rank=meta.query(query_embeddings=vectors([request.query]),n_results=meta.count())['ids'][0]
        order={eid:i for i,eid in enumerate(rank)}
        results.sort(key=lambda e:order.get(e['id'],len(order)))
    return {'items':[dto(e) for e in results],'totalMatches':len(results)}

@app.post('/api/translate')
@serialize
def translate(request:ExerciseInput):
    from .translate import instructions_ko
    e=item(request.exerciseId)
    from .config import DATA
    if not os.getenv('GMS_KEY') and not (DATA/'translations'/(e['id']+'.json')).exists():raise HTTPException(409,'한국어 번역을 위해 서버의 GMS_KEY 설정이 필요합니다.')
    return {'exerciseId':e['id'],'stepsKo':instructions_ko(e)}

@app.post('/api/answer')
@serialize
def answer(request:Question):
    from .rag import graph,cited_sources,extractive_answer
    from .collect_docs import ensure_documents,ensure_item_document
    exercises=[item(eid) for eid in request.exerciseIds]
    if len({e['id'] for e in exercises})!=len(exercises):raise HTTPException(422,'질문할 운동이 중복되었습니다.')
    warnings=[]
    if request.mode=='original':
        for e in exercises:ensure_item_document(e)
        result=extractive_answer(request.exerciseIds,request.question)
    else:
        if not os.getenv('GMS_KEY'):raise HTTPException(409,'문서 기반 AI 답변을 위해 서버의 GMS_KEY 설정이 필요합니다.')
        log=ensure_documents(exercises,request.question);warnings=log['failures']
        result=graph().invoke({'ids':request.exerciseIds,'question':request.question,
            'history':[m.model_dump() for m in request.history]})
    sources=[dict(citationNumber=n,sourceId=s['id'],exerciseId=s['item_id'],kind=s['kind'],title=s['title'],
        sourceUrl=s['url'],text=s['text']) for n,s in cited_sources(result['answer'],result['sources'])]
    return dict(answerMarkdown=result['answer'],citedSources=sources,warnings=warnings,answerModel=result.get('answer_model'),mode=request.mode)

@app.post('/api/parse')
def parse(request:Parse):
    rows,unknown=parse_routine(request.rawText,list(catalog().values()))
    edits=edit(rows,list(catalog().values()),request.equipments)
    return {'parsedRows':[dict(rowId=uuid4().hex,exerciseId=r['exercise']['id'],sets=r['sets'],reps=r['reps'],
        isDefaultApplied=r['sets'] is None or r['reps'] is None,reason='입력에서 확인한 운동',
        missingEquipment=e['missing'],candidates=[dto(c) for c in e['candidates']]) for r,e in zip(rows,edits)],
        'unrecognizedRows':[{'rawLine':line,'reason':'운동명·ID 또는 세트·반복 범위를 확인하세요.'} for line in unknown],
        'summary':totals(rows)}

@app.post('/api/recommend')
def recommendation(request:Recommend):
    from .data import MUSCLE_LABELS
    target=BODY_GROUPS.get(request.bodyPart)
    if target is None:
        if request.bodyPart not in MUSCLE_LABELS:raise HTTPException(422,'추천 부위를 확인하세요.')
        target=[request.bodyPart]
    rows=recommend(list(catalog().values()),request.equipments,request.level,target,request.count,request.sets,request.reps)
    covered={m for r in rows for m in r['exercise']['primaryMuscles']}
    return dict(routineRows=[row_dto(r) for r in rows],generatedCriteria=request.model_dump(),
        muscles=target,missingMuscles=sorted(set(target)-covered))

def valid_candidates(request:Swap):
    internal=internal_rows(request.rows)
    original=next((r for r in request.rows if r.rowId==request.row.rowId),None)
    if original is None or original.model_dump()!=request.row.model_dump():raise HTTPException(409,'루틴이 변경되었습니다. 교체 후보를 다시 확인하세요.')
    row=dict(exercise=item(request.row.exerciseId),sets=request.row.sets,reps=request.row.reps)
    return alternatives(row,list(catalog().values()),request.equipments,[r['exercise']['id'] for r in internal],muscles=request.muscles)

@app.post('/api/alternatives')
def get_alternatives(request:Swap):
    return [dict(exerciseId=e['id'],reason='가용 장비·동일 난도 충족, 기존 주동근 겹침. 서비스 규칙 S1·S2 적용.') for e in valid_candidates(request)]

@app.post('/api/swap')
def apply_swap(request:Swap):
    candidate=next((e for e in valid_candidates(request) if e['id']==request.candidateId),None)
    if not candidate:raise HTTPException(409,'현재 조건에 맞는 교체 후보가 아닙니다.')
    return dict(request.row.model_dump(),exerciseId=candidate['id'],previousExerciseId=request.row.exerciseId,
        reason='서비스 규칙 S1·S2: 가용 장비·동일 난도·주동근 겹침, 나머지 운동·세트·반복 유지.')

@app.post('/api/summary')
def summary(request:Rows):
    rows=internal_rows(request.rows);total=totals(rows)
    dist=distribution(rows)
    return dict(totalSets=total['sets'] if total else 0,estimatedMinutes=total['minutes'] if total else 0,
        muscleDistribution={m:v['세트 수'] for m,v in dist.items() if v['운동 수']},
        missingMuscles=[m for m,v in dist.items() if not v['운동 수']])

dist=ROOT/'frontend/dist'

class FrontendFiles(StaticFiles):
    """Windows 레지스트리의 잘못된 .js MIME과 기존 304 캐시 영향을 차단한다."""
    def file_response(self,full_path,stat_result,scope,status_code=200):
        media={'.js':'text/javascript','.mjs':'text/javascript','.css':'text/css',
            '.json':'application/json','.svg':'image/svg+xml'}.get(Path(full_path).suffix.lower())
        return FileResponse(full_path,status_code=status_code,stat_result=stat_result,
            media_type=media,headers={'Cache-Control':'no-store'})

if dist.exists():
    app.mount('/assets',FrontendFiles(directory=dist/'assets'),name='assets')

@app.get('/')
def index():
    if not (dist/'index.html').exists():raise HTTPException(503,'먼저 frontend 폴더에서 npm run build를 실행하세요.')
    return FileResponse(dist/'index.html',media_type='text/html',headers={'Cache-Control':'no-store'})
