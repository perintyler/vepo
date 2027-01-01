from source import fetch
import os,json,sys,subprocess
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
def inputs(folder):
    root=Path(__file__).parent.parent
    recipe=(root/'pack292'/'route.json').read_bytes()
    assert sha256(recipe).hexdigest()=='bf4e7c4ec664ca94308804483a238ac5d32c119c2ce1b2596281ab4e98a96662'
    R=json.loads(recipe)
    ix=json.loads((root/'obligations11'/'sources.json').read_bytes())
    D=[fetch(ix,folder,R[s])for s in ('old','new')]
    parts={p:b''.join(D[t][p][a:b]for t,a,b in spans)for p,spans in R['partial'].items()}
    return R,D,parts
if __name__=='__main__':
    R,D,parts=inputs(sys.argv[1])
    exe=subprocess.check_output(['rustup','which','rustfmt'],text=True).strip()
    assert sha256(Path(exe).read_bytes()).hexdigest()=='c62df63e460313be5b330d02ee95735fb170f5e57f7211606bc145ce3c09f9a5'
    print(subprocess.check_output([exe,'--version'],text=True).strip())
    totals=[0,0,0]
    with TemporaryDirectory(dir=os.environ.get("TMPDIR"))as tmp:
        cfg=Path(tmp)/'rustfmt.toml'
        cfg.write_bytes(b'')
        def test(b):
            totals[0]+=1;totals[1]+=len(b)
            assert totals[0]<=40 and totals[1]<=16777216 and len(b)<2097152
            x=subprocess.run([exe,'--edition','2021','--emit','stdout','--config-path',cfg,'--color','never'],input=b,capture_output=True,cwd=tmp)
            totals[2]+=len(x.stdout)+len(x.stderr)
            assert totals[2]<41943040
            if x.stderr:print("diagnostic",x.stderr.splitlines()[0][:180])
            return (int(x.returncode==0 and (not b or bool(x.stdout))),int(b==x.stdout),x.returncode)
        for x,ok in [(b'fn example() {\n',0),(b'fn example() {}\n',1),(b'fn probe() { missing_symbol(); }\n',1)]:
            z=test(x)
            print('control',z)
            assert z[0]==ok
        for p,x in sorted(parts.items()):
            rows=[D[0].get(p,b''),x,D[1].get(p,b'')]
            print('file',R['paths'].index(p),p,list(map(len,rows)),[test(b)for b in rows],sha256(x).hexdigest(),flush=True)
    print('work',totals)
