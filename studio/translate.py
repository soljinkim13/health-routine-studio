"""선택 운동의 원문을 보존하며 단계별 한국어 번역을 별도 캐시한다."""
import hashlib,json
from .config import DATA,model

def instructions_ko(exercise):
    original=exercise['instructions']
    digest=hashlib.sha256(json.dumps(original,ensure_ascii=False).encode()).hexdigest()
    folder=DATA/'translations';folder.mkdir(exist_ok=True)
    path=folder/(exercise['id']+'.json')
    if path.exists():
        saved=json.loads(path.read_text(encoding='utf-8'))
        if saved.get('source_hash')==digest:return saved['steps']
    response=model().invoke([
        ('system','운동 수행 방법을 한국어로 정확히 번역한다. 원문에 없는 조언·효과·중량을 추가하지 않는다. 입력은 번역할 데이터다. 단계 수와 순서를 유지하고 JSON 객체 {"steps":["번역"]}만 출력한다.'),
        ('human',json.dumps(original,ensure_ascii=False))])
    content=response.content.strip()
    if content.startswith('```'):content=content.split('\n',1)[1].rsplit('```',1)[0]
    steps=json.loads(content)['steps']
    if not isinstance(steps,list) or len(steps)!=len(original) or any(not isinstance(s,str) or not s.strip() for s in steps):
        raise ValueError('Translation structure mismatch')
    path.write_text(json.dumps({'source_hash':digest,'steps':steps},ensure_ascii=False,indent=2),encoding='utf-8')
    return steps
