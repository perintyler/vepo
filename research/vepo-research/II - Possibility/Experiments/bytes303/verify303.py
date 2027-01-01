from visit_route import *
from source import fetch
from mod294 import parse,src
from order295 import test
from tempfile import TemporaryDirectory
import os,subprocess
def check(folder,plan):
    ix=json.loads((Path(__file__).parent.parent/'obligations11'/'sources.json').read_bytes())
    D=[fetch(ix,folder,r)for r in REFS]
    X=[]
    print("bytes",replay(*D,plan,Work(),X.append))
    paths=sorted(X[0])
    parts=[(paths[i],X[t][paths[i]]) for t,row in enumerate(plan['batches'],1)for i in row if X[t][paths[i]]!=X[-1][paths[i]]]
    assert len(parts)==14
    T=parse(D,{'crates/demo/src/'+str(i)+'.rs':b for i,(p,b)in enumerate(parts)})
    for t,state in enumerate(X):print('stage',t,test(state,T))
    exe=subprocess.check_output(['rustup','which','rustfmt'],text=True).strip()
    assert sha256(Path(exe).read_bytes()).hexdigest()=='c62df63e460313be5b330d02ee95735fb170f5e57f7211606bc145ce3c09f9a5'
    with TemporaryDirectory(dir=os.environ.get('TMPDIR'))as tmp:
        cfg=Path(tmp)/'rustfmt.toml';cfg.write_bytes(b'')
        size=output=0
        for p,b in [('invalid',b'fn test() {\n'),*parts]:
            size+=len(b);assert size<=16*1024**2
            z=subprocess.run([exe,'--edition','2021','--emit','stdout','--config-path',cfg,'--color','never'],cwd=tmp,input=b,capture_output=True)
            output+=len(z.stdout)+len(z.stderr);assert output<=40*1024**2
            print('probe',p,len(b),z.returncode,b==z.stdout,z.stderr[:120])
        print("sizes",size,output)
