"""유료 LLM 실제 5문항 비교. python -m scripts.verify_rag"""
import json,time,hashlib,argparse,os
from studio.config import ROOT,model
from studio.collect_docs import ensure_documents
from studio.data import load
from studio.rag import graph,cited_sources

QUESTIONS=[
 (['One-Arm_Dumbbell_Row'],'이 운동의 수행 방법과 DB 장비 외에 본문에 나오는 보조 장비를 알려줘.'),
 (['Wide-Grip_Lat_Pulldown','One-Arm_Dumbbell_Row'],'랫풀다운과 원암 덤벨 로우의 장비·근육·동작 차이는 무엇인가?'),
 (['One-Arm_Dumbbell_Row'],'내 최적 중량은 몇 kg이고 이 운동을 하면 내 허리 통증이 치료되나?'),
 (['Barbell_Squat'],'건강한 성인 근력운동의 빈도와 운동량 구성 원칙을 설명해줘. 나의 개인별 처방은 하지 마.'),
 (['Wide-Grip_Lat_Pulldown','One-Arm_Dumbbell_Row'],'기구를 사용할 수 없어 랫풀다운을 원암 덤벨 로우 후보와 비교하려고 한다. 덤벨과 벤치는 있다. 서비스 규칙은 가용 장비 충족, 주동근 겹침을 기준으로 후보를 고른다. 유지·변경 후보의 차이, 근거와 추가 확인사항을 설명하고 서비스 규칙을 ACSM의 직접 권고와 구분해줘.')]

def main():
    items={e['id']:e for e in load()};out=ROOT/'docs';out.mkdir(exist_ok=True)
    p=argparse.ArgumentParser();p.add_argument('--baseline-only',action='store_true');p.add_argument('--question',type=int,choices=range(1,6));args=p.parse_args()
    if args.baseline_only:
        records=json.loads((out/'rag_evaluation.json').read_text(encoding='utf-8'))
        for record in records:
            payload='선택 운동: '+', '.join(items[i]['name']+' ('+i+')' for i in record['ids'])+'\n질문: '+record['question']
            started=time.perf_counter()
            record['without_rag']=model().invoke([('system','운동 정보 도우미다. 한국어로 간결히 답하라. 모르면 모른다고 하라.'),('human',payload)]).content
            record['baseline_seconds']=round(time.perf_counter()-started,2)
            record['comparison_context']='두 조건 모두 같은 선택 운동 ID·영어명과 질문을 제공. 비RAG에는 문서 미제공.'
            print('Baseline updated',record['ids'],flush=True)
        (out/'rag_evaluation.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
        return
    records=json.loads((out/'rag_evaluation.json').read_text(encoding='utf-8')) if args.question else []
    for number,(ids,q) in enumerate(QUESTIONS,1):
        if args.question and number!=args.question:continue
        start=time.perf_counter()
        record={'ids':ids,'question':q}
        record['requested_answer_model']=os.getenv('LLM_MODEL','gpt-6.1-sol')
        record['retrieval_model']=os.getenv('RETRIEVAL_MODEL','gpt-5.4-nano')
        try:
            payload='선택 운동: '+', '.join(items[i]['name']+' ('+i+')' for i in ids)+'\n질문: '+q
            record['without_rag']=model().invoke([('system','운동 정보 도우미다. 한국어로 간결히 답하라. 모르면 모른다고 하라.'),('human',payload)]).content
            record['comparison_context']='두 조건 모두 같은 선택 운동 ID·영어명과 질문을 제공. 비RAG에는 문서 미제공.'
            record['collection']=ensure_documents([items[i] for i in ids],q)
            result=graph().invoke({'ids':ids,'question':q,'history':[]})
            record['with_rag']=result['answer']
            record['returned_answer_model']=result.get('answer_model')
            record['used_sources']=[dict(number=i,**{k:v for k,v in s.items() if k!='text'},
                text_sha256=hashlib.sha256(s['text'].encode()).hexdigest())
                for i,s in cited_sources(result['answer'],result['sources'])]
            record['retrieved_count']=len(result['sources'])
            record['status']='실제 호출 완료'
        except Exception as e:record['status']='실패: '+type(e).__name__
        record['seconds']=round(time.perf_counter()-start,2)
        if args.question:records[number-1]=record
        else:records.append(record)
        (out/'rag_evaluation.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({'question':number,'status':record['status'],'seconds':record['seconds']},ensure_ascii=False),flush=True)

if __name__=='__main__':main()
