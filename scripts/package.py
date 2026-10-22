"""실행에 필요한 소스·배포 허용 데이터·검증 자료만 묶는다."""
import zipfile,os
from studio.config import ROOT

if __name__=='__main__':
    out=ROOT/'output';out.mkdir(exist_ok=True)
    target=out/'health_routine_studio_mvp.zip'
    roots=['app.py','run.ps1','run_streamlit.ps1','README.md','requirements.txt','requirements.lock.txt','.env.example','.gitignore',
           '.streamlit','studio','scripts','tests','docs','frontend']
    files=[]
    for name in roots:
        p=ROOT/name
        if p.is_file():files.append(p)
        elif p.is_dir():files.extend(f for f in p.rglob('*') if f.is_file() and not {'__pycache__','node_modules','.vite'}.intersection(f.parts))
    allowed=['audit.json','exercises.json','sample.json','korean_names.json','LICENSE.free-exercise-db',
             'source_probe.json','video_openapi.json','video_probe.json','raw/exercises.json']
    files.extend(ROOT/'data'/name for name in allowed if (ROOT/'data'/name).is_file())
    with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(set(files)):z.write(p,p.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(target) as z:
        names=z.namelist()
        assert not any(n=='.env' or n.startswith(('data/private/','data/models/','data/chroma/','.venv/')) for n in names)
        assert 'app.py' in names and 'docs/rag_comparison.md' in names
        secret=os.getenv('GMS_KEY','').encode()
        if secret and any(secret in z.read(name) for name in names):
            raise RuntimeError('Secret found in package')
    print('Created:',target.name,'files:',len(names),'bytes:',target.stat().st_size)
