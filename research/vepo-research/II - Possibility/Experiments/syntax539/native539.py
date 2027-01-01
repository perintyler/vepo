from witness538 import *
from attachment_check import SOURCE as source,ROOT as root_pattern,targets
from tempfile import TemporaryDirectory
import subprocess,os,re
src=source.fullmatch
root=root_pattern.fullmatch

def native():
    exe=subprocess.check_output(['rustup','which','rustfmt'],text=True).strip()
    assert sha256(Path(exe).read_bytes()).hexdigest()=='c62df63e460313be5b330d02ee95735fb170f5e57f7211606bc145ce3c09f9a5'
    size=output=0
    def run(tag,X,local=False):
        nonlocal size,output
        with TemporaryDirectory(dir=os.environ.get("TMPDIR"))as tmp:
            folder=Path(tmp).resolve()
            cfg=folder/'rustfmt.toml'
            cfg.write_bytes(b'')
            X={p:b for p,b in X.items()if b and src(p)}
            n=sum(map(len,X.values()));size+=n
            assert n<8*1024**2 and size<40*1024**2
            for p,b in X.items():
                assert re.fullmatch('[a-zA-Z0-9._/-]+',p)and '..'not in Path(p).parts
                assert all(r.group(1)==b'"linux.rs"'for r in re.finditer(rb'#\s*\[\s*path\s*=\s*([^\]]+)\]',b))
                assert not re.search(rb'#\s*\[\s*cfg_attr[^\]]*\bpath\s*=',b)
                q=folder/p
                q.parent.mkdir(parents=True,exist_ok=True)
                q.write_bytes(b)
            args=sorted(p for p in X if local or root(p))
            z=subprocess.run([exe,'--edition','2021','--emit','stdout','--config-path',cfg,'--color','never',*(['--config','skip_children=true'] if local else []),*args],cwd=folder,capture_output=True,timeout=60)
            output+=len(z.stdout)+len(z.stderr)
            assert output<80*1024**2
            names=re.findall(rb'(?m)^'+re.escape(bytes(folder))+rb'/(crates/[A-Za-z0-9._/-]+\.rs):$',z.stdout)
            sent={p.decode()for p in names}
            assert sent<=X.keys()
            print(tag,z.returncode,len(args),len(X),len(names),len(sent),len(z.stdout.replace(bytes(folder),b"TMP")),z.stderr.decode().replace(str(folder),'TMP')[:800].strip(),flush=True)
            return z.returncode==0 and sent==X.keys()
    return run

def optimum(a):
    N,M,L=load()
    assert a.mapping==data()[0] and a.total==N
    base,target,count,x,bounds=solve(N,M,L,set(),Work())
    assert count==2**205
    pins=[i if x[i] else -i for i,k in M.items() if 2*k!=N]
    fixed,C=simplify(a.clauses,pins,Work())
    free=M.keys()-set(map(abs,fixed))
    witness=lift(a.atlas,{i:x[i] for i in a.source},a.archive)
    image=observe(a.atlas.paths,a.atlas.materialize(witness),Work())
    assert fingerprint(image)=='842f4abf1162105e643a14c0ff79ac39004d5b280b453274f43adb8f32fe4497'
    return image,x,free,C

def main():
    run=native()
    old,new=map(read_snapshot,REFS)
    a=Attached(old,new)
    for j,state in enumerate([old,new]):
        assert run('endpoint'+str(j),observe(a.atlas.paths,state,Work()))
    image,x,free,C=optimum(a)
    print('free',len(free),sorted(free & a.gates.keys()),'clauses',C)
    print('passes',run('winner',image))
    sizes=Counter()
    for p,s in zip(a.atlas.paths,a.atlas.streams):
        if not src(p):continue
        ids={a.atlas.rep[abs(g)] for g,b in s if g and a.atlas.rep[abs(g)] in free}
        if not ids:continue
        edges=[(g,list(targets(p,b))) for g,b in s if g and a.atlas.rep[abs(g)] in free and list(targets(p,b))]
        print('vary',p,p in image,len(ids),len(image.get(p,b'')),edges)
        if p in image:sizes[len(ids)]+=1
    print('sizes',sorted(sizes.items()))
if __name__=='__main__':main()
