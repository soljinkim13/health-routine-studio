"""확인한 공식 출처의 실제 응답을 로컬 비공개 캐시에 보존한다."""
import json
from bs4 import BeautifulSoup
from scripts.collect import session
from studio.config import DATA
from studio.collect_docs import ACSM,PMC

def main():
    private=DATA/'private';private.mkdir(exist_ok=True)
    report=[]
    for name,url in [('acsm',ACSM),('pmc',PMC),('portal','https://www.data.go.kr/data/15108846/openapi.do'),
      ('pmc_oa','https://www.ncbi.nlm.nih.gov/pmc/utils/oa/oa.fcgi?id=PMC12965823')]:
        try:
            r=session().get(url,timeout=45)
            (private/f'{name}.html').write_text(r.text,encoding='utf-8')
            soup=BeautifulSoup(r.text,'html.parser')
            for tag in soup(['script','style','nav','footer','header']):tag.decompose()
            body=soup.select_one('article') or soup.select_one('main')
            if name=='acsm':
                heading=soup.find(id='h-the-nbsp-clear-nbsp-message-consistency-beats-complexity-nbsp')
                if heading:body=heading.parent
            text=body.get_text('\n',strip=True) if body else ''
            usable=r.ok and len(text)>800 and 'Checking your browser' not in text
            report.append({'source':name,'url':url,'status':r.status_code,'usable_article':usable,'characters':len(text)})
            if usable and name in ['acsm','pmc']:
                doc={'title':'ACSM 2026 resistance training guidelines' if name=='acsm' else 'Resistance Training Prescription: Overview of Reviews',
                     'url':url,'kind':'공식 구성 원칙' if name=='acsm' else '논문 원문','text':text}
                (private/f'{name}.json').write_text(json.dumps(doc,ensure_ascii=False),encoding='utf-8')
        except Exception as e:report.append({'source':name,'error':type(e).__name__})
    (DATA/'source_probe.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))

if __name__=='__main__':main()
