"""실제 토크나이저로 길이·잘림 방지·임베딩 자원을 검사한다."""
import json,statistics
import torch
from studio.config import DATA,ROOT
from studio.data import load,meta_text
from studio.store import encoder,chunks,token_count,token_windows,SIZE,OVERLAP,policy

def stats(values):
    s=sorted(values)
    return {'min':min(s),'median':statistics.median(s),'p90':s[int((len(s)-1)*.9)],'max':max(s)}

if __name__=='__main__':
    items=load();model=encoder()
    meta=[meta_text(e) for e in items]
    instructions=['\n'.join(f'{i}. {t}' for i,t in enumerate(e['instructions'],1)) for e in items]
    parts=[p for text in instructions for p in chunks(text)]
    windows=[p for text in meta for p in token_windows(text,SIZE,OVERLAP)]
    external=[]
    for name in ['acsm','pmc']:
        path=DATA/'private'/(name+'.json')
        if not path.exists():continue
        text=json.loads(path.read_text(encoding='utf-8'))['text']
        if name=='pmc':
            text=text.split('\nREFERENCES\n')[0]
            if '\nAbstract\n' in text:text=text.split('\nAbstract\n',1)[1]
        external+=chunks(text)
    all_lengths=[token_count(p) for p in parts+windows+external]
    report={'policy':policy(),'device':str(model.device),'cuda_available':torch.cuda.is_available(),
      'dimensions':model.get_sentence_embedding_dimension(),'model_max_tokens':model.max_seq_length,
      'metadata_chars':stats([len(x) for x in meta]),'instructions_chars':stats([len(x) for x in instructions]),
      'metadata_records':len(meta),'metadata_embedding_windows':len(windows),
      'exercise_document_chunks':len(parts),'external_document_chunks':len(external),
      'encoded_input_token_lengths':stats(all_lengths),'over_model_limit':sum(n>model.max_seq_length for n in all_lengths)}
    assert report['over_model_limit']==0
    (ROOT/'docs/embedding_audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))
