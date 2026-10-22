"""앱 종료 후 순차 검증하며 같은 DB를 여러 프로세스에서 열지 않는다."""
import json,subprocess,sys,importlib.metadata as metadata
from pathlib import Path
from studio.config import ROOT,DATA
from studio.data import load,requirements

if __name__=='__main__':
    items=load()
    for e in items:e['requiredEquipment']=requirements(e)
    (DATA/'exercises.json').write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding='utf-8')
    index=subprocess.run([sys.executable,'-m','scripts.index'],capture_output=True,text=True,encoding='utf-8',errors='replace')
    if index.returncode:
        print(index.stderr);sys.exit(index.returncode)
    run=subprocess.run([sys.executable,'-m','pytest','-q'],capture_output=True,text=True,encoding='utf-8',errors='replace')
    (ROOT/'docs/test_results.txt').write_text(run.stdout+'\n'+run.stderr,encoding='utf-8')
    packages=['streamlit','langchain','langchain-core','langchain-openai','langchain-chroma','langchain-community',
      'langchain-text-splitters','langgraph','langsmith','chromadb','openai','requests','python-dotenv','typing-extensions','sentence-transformers']
    versions={p:metadata.version(p) for p in packages}
    (ROOT/'docs/installed_versions.json').write_text(json.dumps(versions,indent=2),encoding='utf-8')
    freeze=subprocess.run([sys._base_executable,'-m','pip','--python',sys.executable,'freeze'],capture_output=True,text=True,encoding='utf-8',errors='replace')
    if freeze.returncode==0:(ROOT/'requirements.lock.txt').write_text(freeze.stdout,encoding='utf-8')
    print(run.stdout)
    sys.exit(run.returncode)
