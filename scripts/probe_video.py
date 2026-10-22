import json,re
from studio.config import DATA
from scripts.collect import session

if __name__=='__main__':
    html=(DATA/'private/portal.html').read_text(encoding='utf-8')
    spec=json.loads(re.search(r'const swaggerJson = `(.*?)`;',html,re.S).group(1))
    (DATA/'video_openapi.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2),encoding='utf-8')
    url=spec['swaggerOprtinVOs'][0]['oprtinUrl']
    try:
        r=session().get(url,params={'pageNo':1,'numOfRows':1,'resultType':'JSON'},timeout=40)
        result={'url':url,'status':r.status_code,'body':r.text[:2000],
            'decision':'인증키 없음. 실제 영상 레코드/자막/설명은 확보하지 못함. 운동 DB 연결과 RAG 활용 보류.'}
    except Exception as e:result={'url':url,'error':type(e).__name__,'decision':'실제 응답 미확보, 활용 보류'}
    (DATA/'video_probe.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))
