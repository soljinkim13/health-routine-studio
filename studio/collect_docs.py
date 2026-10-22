import hashlib
import json
import time
from bs4 import BeautifulSoup
from .config import DATA, model
from .prompts import QUERY, SELECT
from .store import index_external,index_exercise_document
from scripts.collect import session

ACSM='https://acsm.org/resistance-training-guidelines-update-2026/'
PMC='https://pmc.ncbi.nlm.nih.gov/articles/PMC12965823/'

def discover_official_candidates(queries,question):
    """공식 검색 API의 제목 결과 중 확인한 원문만 후보로 허용한다."""
    terms=' '.join(queries).lower()
    is_principle=any(t in question.lower() for t in ['빈도','운동량','강도','점진','원칙','루틴','acsm'])
    if not is_principle:return [],{'status':'운동 자체 문서 검색만 수행','queries':queries}
    search='resistance training' if any(t in terms for t in ['training','frequency','volume','acsm']) else 'resistance training guidelines'
    path=DATA/'private'/('search-'+hashlib.sha256(search.encode()).hexdigest()+'.json')
    cached=path.exists()
    if cached:results=json.loads(path.read_text(encoding='utf-8'))
    else:
        r=session().get('https://acsm.org/wp-json/wp/v2/search',params={'search':search,'per_page':20},timeout=40)
        r.raise_for_status();results=r.json()
        if not isinstance(results,list):raise ValueError('invalid source search response')
        path.write_text(json.dumps(results,ensure_ascii=False),encoding='utf-8')
    matches=[r for r in results if r.get('url','').rstrip('/')==ACSM.rstrip('/')]
    candidates=[]
    if matches:
        candidates.append({'id':'acsm','title':matches[0]['title'],'summary':'공식 검색 결과: 건강한 성인 근력운동 빈도·운동량·강도·구성 원칙','url':ACSM})
        candidates.append({'id':'pmc','title':'ACSM 2026 Resistance Training Prescription: Overview of Reviews',
            'summary':'ACSM 공식 설명과 대응 확인한 position stand 연구 원문','url':PMC})
    return candidates,{'provider':'ACSM WordPress search','query':search,'result_count':len(results),
        'allowed_count':len(matches),'cache_hit':cached,'excluded_unverified_urls':len(results)-len(matches)}

def ensure_item_document(e):
    private=DATA/'private';private.mkdir(exist_ok=True)
    path=private/(e['id']+'-original.json')
    cached=path.exists()
    if cached:original=json.loads(path.read_text(encoding='utf-8'))
    else:
        time.sleep(.2)
        url='https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/exercises/'+e['id']+'.json'
        r=session().get(url,timeout=40);r.raise_for_status();original=r.json()
        # 개별 JSON에 ID가 없을 수 있어 파일명과 영어 이름을 대조한다.
        if original.get('name')!=e['name'] or not original.get('instructions'):
            raise ValueError('item source mismatch')
        path.write_text(json.dumps(original,ensure_ascii=False),encoding='utf-8')
    text='\n'.join(f'{i}. {s}' for i,s in enumerate(original['instructions'],1))
    index_exercise_document(e,text)
    return {'id':e['id'],'cache_hit':cached,'url':e['url'],'characters':len(text)}

def json_call(prompt,payload):
    text=model('retrieval').invoke([('system',prompt),('human',json.dumps(payload,ensure_ascii=False))]).content
    return json.loads(text.strip().removeprefix('```json').removeprefix('```').removesuffix('```').strip())

def ensure_documents(items,question):
    key=hashlib.sha256(json.dumps(['dynamic-v3',sorted(e['id'] for e in items),question],ensure_ascii=False).encode()).hexdigest()
    private=DATA/'private';private.mkdir(exist_ok=True)
    cache=private/f'query-{key}.json'
    if cache.exists():
        result=json.loads(cache.read_text(encoding='utf-8'))
        for e in items:ensure_item_document(e)
        for source in result.get('selected',[]):
            p=private/(source+'.json')
            if source in ['acsm','pmc'] and p.exists():index_external(json.loads(p.read_text(encoding='utf-8')))
        result['cache_hit']=True
        return result
    queries=json_call(QUERY,{'items':[e['name'] for e in items],'question':question})['queries']
    queries=list(dict.fromkeys([e['name'] for e in items]+[q for q in queries if isinstance(q,str)]))
    # 사전에 확인한 공식 출처에서 후보를 검색한다.
    candidates=[{'id':e['id'],'title':e['name'],'summary':'운동 자체의 수행 방법 원문','url':e['url']} for e in items]
    external,search_log=discover_official_candidates(queries,question)
    candidates+=external
    selected=json_call(SELECT,{'queries':queries,'question':question,'candidates':candidates})['selected_ids']
    selected=set(selected)|{e['id'] for e in items}
    log={'queries':queries,'search':search_log,'selected':[],'rejected':[],'failures':[],'cache_hit':False,'item_fetches':[]}
    for c in candidates:
        if c['id'] not in selected:log['rejected'].append(c['id']);continue
        if c['id'] not in ['acsm','pmc']:
            e=next(e for e in items if e['id']==c['id'])
            log['item_fetches'].append(ensure_item_document(e))
            log['selected'].append(c['id']);continue
        target=private/(c['id']+'.json')
        try:
            if target.exists():doc=json.loads(target.read_text(encoding='utf-8'))
            else:
                time.sleep(1)
                r=session().get(c['url'],timeout=40);r.raise_for_status()
                soup=BeautifulSoup(r.text,'html.parser')
                for tag in soup(['script','style','nav','footer','header']):tag.decompose()
                body=soup.select_one('article') or soup.select_one('main')
                if c['id']=='acsm':
                    heading=soup.find(id='h-the-nbsp-clear-nbsp-message-consistency-beats-complexity-nbsp')
                    if heading:body=heading.parent
                if body is None:raise ValueError('article unavailable')
                text=body.get_text('\n',strip=True)
                if len(text)<800 or 'Checking your browser' in text:raise ValueError('blocked')
                doc={'title':c['title'],'url':c['url'],'kind':'공식 구성 원칙' if c['id']=='acsm' else '논문 원문','text':text}
                target.write_text(json.dumps(doc,ensure_ascii=False),encoding='utf-8')
            index_external(doc);log['selected'].append(c['id'])
        except Exception:
            log['failures'].append(c['id']+': 본문 수집 실패; 근거로 사용하지 않음')
    if not log['failures']:cache.write_text(json.dumps(log,ensure_ascii=False),encoding='utf-8')
    return log
