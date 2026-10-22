import os
import hashlib
import json
import numpy as np
from functools import lru_cache
from filelock import FileLock
import chromadb
from chromadb.config import Settings
from .config import DATA, SIZE, OVERLAP
from .data import meta_text

DATA.mkdir(exist_ok=True)
_owner=FileLock(str(DATA/'.chroma-owner.lock'),thread_local=False)
POLICY_VERSION='token-safe-window-mean-v1'

def policy():
    return {'version':POLICY_VERSION,'model':os.getenv('EMBEDDING_MODEL','sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'),
        'chunk_tokens':SIZE,'overlap_tokens':OVERLAP}

def policy_id():
    return hashlib.sha256(json.dumps(policy(),sort_keys=True).encode()).hexdigest()[:16]

def token_count(text):
    return len(encoder().tokenizer(text,add_special_tokens=True,truncation=False,verbose=False)['input_ids'])

def token_windows(text,size,overlap):
    """원문 문자 구간을 보존하면서 재토큰화한 실제 길이까지 확인한다."""
    if not text:return []
    model=encoder();tokenizer=model.tokenizer
    if not tokenizer.is_fast:raise ValueError('offset mapping을 제공하는 tokenizer가 필요합니다.')
    limit=model.max_seq_length
    if not 0<=overlap<size or size+tokenizer.num_special_tokens_to_add(False)>limit:
        raise ValueError('청크 토큰 설정이 임베딩 모델 입력 한도를 초과합니다.')
    offsets=tokenizer(text,add_special_tokens=False,truncation=False,return_offsets_mapping=True,verbose=False)['offset_mapping']
    if not offsets:return [text] if token_count(text)<=limit else []
    result=[];start=0
    while start<len(offsets):
        end=min(start+size,len(offsets))
        left=0 if start==0 else offsets[start][0]
        while end>start:
            right=len(text) if end==len(offsets) else offsets[end-1][1]
            piece=text[left:right]
            if token_count(piece)<=size+tokenizer.num_special_tokens_to_add(False):break
            end-=1
        if end==start:raise ValueError('문자를 보존하며 토큰 청크를 만들 수 없습니다.')
        result.append(piece)
        if end==len(offsets):break
        start=max(start+1,end-overlap)
    return result

@lru_cache(maxsize=1)
def encoder():
    from sentence_transformers import SentenceTransformer
    name=os.getenv('EMBEDDING_MODEL','sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')
    cache=DATA/'models'
    cached=bool(list(cache.glob('models--'+name.replace('/','--')+'/snapshots/*/config.json')))
    return SentenceTransformer(name,cache_folder=str(cache),local_files_only=cached)

def vectors(texts):
    # 메타데이터는 1행·1벡터를 유지한다. 긴 텍스트 전체를 안전한 창으로
    # 임베딩한 뒤 정규화 평균으로 합쳐 끝부분의 필드가 잘리지 않게 한다.
    model=encoder();window_size=min(SIZE,model.max_seq_length-model.tokenizer.num_special_tokens_to_add(False))
    groups=[token_windows(text,window_size,min(OVERLAP,window_size-1)) for text in texts]
    if any(not group for group in groups):raise ValueError('빈 텍스트는 임베딩할 수 없습니다.')
    flat=[part for group in groups for part in group]
    if any(token_count(part)>model.max_seq_length for part in flat):raise ValueError('embedding truncation prevented')
    embeddings=model.encode(flat,normalize_embeddings=True,batch_size=32)
    result=[];offset=0
    for group in groups:
        value=np.mean(embeddings[offset:offset+len(group)],axis=0)
        result.append((value/max(float(np.linalg.norm(value)),1e-12)).tolist())
        offset+=len(group)
    return result

@lru_cache(maxsize=1)
def collections():
    # 로컬 저장소의 여러 프로세스 동시 접근을 차단한다.
    # Streamlit 세션들은 같은 프로세스의 연결을 공유한다.
    _owner.acquire(timeout=0)
    client=chromadb.PersistentClient(path=str(DATA/'chroma'),settings=Settings(anonymized_telemetry=False))
    cols=(client.get_or_create_collection('exercise_meta'),client.get_or_create_collection('exercise_docs'))
    manifest=DATA/'chroma/index-policy.json'
    current=json.loads(manifest.read_text(encoding='utf-8')) if manifest.exists() else None
    if ((cols[0].count() and current!=policy()) or (DATA/'chroma/.reindex-in-progress').exists()) and os.getenv('STUDIO_REINDEX')!='1':
        raise ValueError('색인 정책이 변경됐습니다. 앱을 종료하고 python -m scripts.reindex 를 실행하세요.')
    return cols

def chunks(text):
    return token_windows(text,SIZE,OVERLAP)

def upsert(col, rows):
    if not rows:return
    rows=[dict(r,meta=dict(r['meta'],embedding_policy=policy_id())) for r in rows]
    existing=col.get(ids=[r['id'] for r in rows],include=['documents','metadatas'])
    current={i:(t,m) for i,t,m in zip(existing['ids'],existing['documents'],existing['metadatas'])}
    rows=[r for r in rows if current.get(r['id'])!=(r['text'],r['meta'])]
    for start in range(0,len(rows),32):
        batch=rows[start:start+32]
        if batch:
            col.upsert(ids=[r['id'] for r in batch],documents=[r['text'] for r in batch],
                metadatas=[r['meta'] for r in batch],embeddings=vectors([r['text'] for r in batch]))

def index_items(items):
    meta,docs=collections()
    rows=[]
    for e in items:
        shared={'item_id':e['id'],'title':e['name_ko']+' / '+e['name'],'url':e['url']}
        rows.append({'id':e['id'],'text':meta_text(e),'meta':dict(shared,kind='항목 메타데이터')})
    upsert(meta,rows)
    (DATA/'chroma/index-policy.json').write_text(json.dumps(policy(),ensure_ascii=False,indent=2),encoding='utf-8')
    return {'metadata':meta.count(),'documents':docs.count()}

def index_exercise_document(e,text):
    _,col=collections()
    old=col.get(where={'doc_id':e['id']+':instructions'})['ids']
    rows=[{'id':f"{e['id']}:instructions:{i}",'text':chunk,'meta':{
        'item_id':e['id'],'doc_id':e['id']+':instructions','chunk':i,
        'title':e['name_ko']+' / '+e['name'],'url':e['url'],'kind':'운동 설명 원문'}}
        for i,chunk in enumerate(chunks(text))]
    upsert(col,rows)
    obsolete=set(old)-{r['id'] for r in rows}
    if obsolete:col.delete(ids=list(obsolete))

def index_external(doc):
    _,col=collections()
    did=hashlib.sha256(doc['url'].encode()).hexdigest()[:16]
    old=col.get(where={'doc_id':did})['ids']
    text=doc['text']
    if doc['kind']=='논문 원문':
        # 참고문헌 제목 목록이 본문 결론으로 검색되지 않게 한다.
        text=text.split('\nREFERENCES\n')[0]
        if '\nAbstract\n' in text:text=text.split('\nAbstract\n',1)[1]
    rows=[{'id':f'global:{did}:{i}','text':t,'meta':{'item_id':'global','doc_id':did,
      'title':doc['title'],'url':doc['url'],'kind':doc['kind'],'chunk':i}}
      for i,t in enumerate(chunks(text))]
    upsert(col,rows)
    obsolete=set(old)-{r['id'] for r in rows}
    if obsolete:col.delete(ids=list(obsolete))

def unpack(result):
    return [dict(m,text=t,id=i) for i,t,m in zip(result['ids'],result['documents'],result['metadatas'])]

def retrieve(ids,question,k):
    meta,docs=collections()
    if not meta.count():raise ValueError('index missing')
    # 선택 ID의 메타데이터를 직접 가져와 반드시 포함한다.
    result=unpack(meta.get(ids=ids,include=['documents','metadatas']))
    if len(result)!=len(ids):raise ValueError('selected metadata missing')
    query=vectors([question])
    principles=any(t in question.lower() for t in ['빈도','운동량','강도','점진','원칙','루틴','acsm'])
    scope={'item_id':{'$in':ids}}
    found=docs.query(query_embeddings=query,n_results=min(k,docs.count()),where=scope,
        include=['documents','metadatas']) if docs.count() else None
    if found:
        result+=unpack({key:found[key][0] for key in ['ids','documents','metadatas']})
    if principles:
        keywords=' frequency volume intensity progression healthy adults resistance training'
        expanded=vectors([question+keywords])
        for kind,quota in [('공식 구성 원칙',min(3,k)),('논문 원문',max(1,k-3))]:
            filt={'$and':[{'item_id':'global'},{'kind':kind}]}
            count=len(docs.get(where=filt)['ids'])
            if count:
                priority=[]
                if kind=='공식 구성 원칙':
                    original=unpack(docs.get(where=filt,include=['documents','metadatas']))
                    # 짧은 토큰 청크에서도 질문에 필요한 공식 원칙 문장이
                    # 누락되지 않도록 실제 수집 본문의 용어로 보완한다.
                    for triggers,anchor in [(['빈도'],'twice a week'),(['운동량','볼륨'],'weekly volume'),(['강도'],'1rm')]:
                        if any(t in question for t in triggers):
                            matches=[d for d in original if anchor in d['text'].lower()]
                            if matches and len(priority)<quota:
                                priority.append(max(matches,key=lambda d:len(d['text'])-d['text'].lower().index(anchor)))
                result+=priority
                remaining=max(0,quota-len(priority))
                if not remaining:continue
                found=docs.query(query_embeddings=expanded,n_results=min(remaining,count),where=filt,include=['documents','metadatas'])
                result+=unpack({key:found[key][0] for key in ['ids','documents','metadatas']})
    # 선택 운동 자체의 수행 방법 본문을 빠짐없이 보완한다.
    for eid in ids:
        own=docs.get(where={'$and':[{'item_id':eid},{'kind':'운동 설명 원문'}]},include=['documents','metadatas'])
        result+=unpack(own)
    seen=set();merged=[]
    for r in result:
        key=(r['url'],r['text'])
        if key not in seen:merged.append(r);seen.add(key)
    return merged
