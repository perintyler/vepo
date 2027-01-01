from visit_route import *
from temporal286 import read
from tempfile import TemporaryDirectory
from mod294 import src,root
import subprocess,sys,os
def reachable(X):
    out={p for p in X if root(p)}
    stack=list(out)
    while stack:
        p=stack.pop()
        for opts in targets(p,X[p]):
            q,=[q for q in opts if q in X]
            if q not in out:
                out.add(q);stack.append(q)
    return out
def main(folder):
    D=read(folder)
    states=[]
    print(replay(*D,json.loads((Path(__file__).parent.parent/'repair311'/'route0.json').read_bytes()),Work(),states.append))
    exe=subprocess.check_output(['rustup','which','rustfmt'],text=True).strip()
    assert sha256(Path(exe).read_bytes()).hexdigest()=='c62df63e460313be5b330d02ee95735fb170f5e57f7211606bc145ce3c09f9a5'
    size=output=0
    def run(tag,X,control=None):
        nonlocal size,output
        with TemporaryDirectory(dir=os.environ.get("TMPDIR"))as tmp:
            folder=Path(tmp).resolve()
            cfg=folder/'rustfmt.toml'
            cfg.write_bytes(b'')
            X={p:b for p,b in X.items()if b and src(p)}
            n=sum(map(len,X.values()));size+=n
            assert n<8*1024**2 and size<160*1024**2
            for p,b in X.items():
                assert re.fullmatch('[a-zA-Z0-9._/-]+',p)and '..'not in Path(p).parts
                assert all(r.group(1)==b'"linux.rs"'for r in re.finditer(rb'#\s*\[\s*path\s*=\s*([^\]]+)\]',b))
                assert not re.search(rb'#\s*\[\s*cfg_attr[^\]]*\bpath\s*=',b)
                q=folder/p
                q.parent.mkdir(parents=True,exist_ok=True)
                q.write_bytes(b)
            args=sorted(p for p in X if root(p))
            z=subprocess.run([exe,'--edition','2021','--emit','stdout','--config-path',cfg,'--color','never',*args],cwd=folder,capture_output=True)
            output+=len(z.stdout)+len(z.stderr)
            assert output<160*1024**2
            names=re.findall(rb'(?m)^'+re.escape(bytes(folder))+rb'/(crates/[A-Za-z0-9._/-]+\.rs):$',z.stdout)
            sent={p.decode()for p in names}
            assert sent<=X.keys()
            print(tag,z.returncode,len(args),len(X),len(names),len(sent),len(z.stdout),z.stderr.decode().replace(str(folder),'TMP')[:130].strip(),flush=True)
            if control is not None:
                assert control==(z.returncode==0)
                if control:assert len(sent)==2
            else:
                graph=reachable(X)
                print('difference',tag,sorted(graph-sent),sorted(sent-graph))
    a='crates/demo/src/'
    test={a+'lib.rs':b'#[path = "linux.rs"]\nmod x;\npub use x::Missing;\n',a+'linux.rs':b'// no such name\n'}
    run('override',test,True)
    run('detached',{**test,a+'garbage.rs':b'fn bad(){'},True)
    run('malformed',{**test,a+'linux.rs':b'fn bad(){'},False)
    run('missing',{a+'lib.rs':test[a+'lib.rs']},False)
    for i,X in enumerate(states):run(i,X)
    print("sizes",size,output)
if __name__=='__main__':main(sys.argv[1])
