from two354 import *
from hashlib import sha256
from tempfile import TemporaryDirectory
import os,subprocess
def reconstruct():
    root=Path(__file__).parent.parent/'two354'
    assert sha256((root/'EVIDENCE.sha256').read_bytes()).hexdigest()=='14a5a5927becdbb4768251abf34e8111433f582ae611ca301c66c7a5e89b67cd'
    raw=(root/'main.log').read_bytes()
    assert sha256(raw).hexdigest()==next(r.split()[0] for r in (root/'EVIDENCE.sha256').read_text().splitlines() if r.endswith("  main.log"))
    t=dict(enumerate(json.loads(raw.splitlines()[2][6:]),1))
    A,M,B=load(sys.argv[1]);P,V,S,C,Q=structure(A,B,Work())
    X,T,R=stage(A,B,P,V,S,C,13,Work())
    novel={}
    for k,state in enumerate(frames(P,X,T,t)):
        for p,b in state.items():
            if b not in [A.get(p),B.get(p)]:novel.setdefault((p,b),k)
    return P,V,S,C,novel
def parse(novel):
    exe=subprocess.check_output(['rustup','which','rustfmt'],text=True).strip()
    assert sha256(Path(exe).read_bytes()).hexdigest()=='c62df63e460313be5b330d02ee95735fb170f5e57f7211606bc145ce3c09f9a5'
    with TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        cfg=Path(tmp)/'rustfmt.toml'; cfg.write_bytes(b'')
        assert len(novel)<=38
        total=out=0
        for (p,b),k in [(('good',b'fn fine(){}'),0),(('bad',b'fn bad(){'),0),*novel.items()]:
            total+=len(b)
            assert total<=32*1024**2
            z=subprocess.run([exe,'--edition','2021','--emit','stdout','--config-path',cfg,'--color','never'],cwd=tmp,input=b,capture_output=True)
            out+=len(z.stdout)+len(z.stderr)
            assert out<=32*1024**2
            print("parse",p,k,sha256(b).hexdigest(),len(b),z.returncode,len(z.stdout),len(z.stderr),flush=True)
            if (z.returncode==0)!=(p!='bad'):print('failure',z.stderr[:200])
        print('bytes',total,out)
if __name__=='__main__':
    P,V,S,C,novel=reconstruct()
    H={i:set()for i in range(1,len(V)+1)}
    for c in C:
        if len(c)==2:H[-c[0]].add(c[1])
    multi=[set(r) for r in components(H,Work()) if len({V[i-1]for i in r})>1]
    hits=trace(P,S,C,set(H),Work())
    for r in multi:
        print("block",sorted(r),sorted({V[i-1]for i in r}))
        print("arcs",[(a,b,hits.get((a,b),[])[:1])for a in sorted(r) for b in sorted(H[a]&r)])
        for p,row in enumerate(S):
            for g,b in row:
                if abs(g)in r:print('part',p,g,len(b),b.lstrip()[:45])
    parse(novel)
