"""검색용 한국어 이름만 추가하고 영어 원문·ID·설명은 보존한다."""
import json
from studio.config import DATA
from studio.data import load
from studio.collect_docs import json_call

if __name__=='__main__':
    items=load();path=DATA/'korean_names.json'
    mapping=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    todo=[e for e in items if e['id'] not in mapping]
    for start in range(0,len(todo),25):
        batch=todo[start:start+25]
        result=json_call('운동 이름을 자연스러운 한국어 검색 이름으로 번역한다. 원암 덤벨 로우, 와이드 그립 랫풀다운처럼 쓴다. JSON 객체 {"names": {"원본 id":"한국어 이름"}}만 출력. id를 변경하지 않는다. 의학적 정보 추가 금지.',
            [{'id':e['id'],'name':e['name']} for e in batch])['names']
        for e in batch:
            name=result.get(e['id'])
            if isinstance(name,str) and name.strip():mapping[e['id']]=name.strip()
        path.write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding='utf-8')
        print('Localized',len(mapping),flush=True)
    for e in items:
        if e['id'] in mapping:
            e['name_ko']=mapping[e['id']]
            e['aliases']=list(dict.fromkeys([e['name'],e['name_ko'],*e['aliases']]))
    (DATA/'exercises.json').write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding='utf-8')
