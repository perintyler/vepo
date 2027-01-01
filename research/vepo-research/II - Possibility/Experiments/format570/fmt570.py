from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from collections import Counter
from attachment_check import SOURCE
from attached_ordinal import Attached,read_snapshot,REFS
from affine_sweep import bits
from order_blocks import Work
import json,re,os,subprocess
exe=subprocess.check_output(['rustup','which','rustfmt'],text=True).strip()
assert sha256(Path(exe).read_bytes()).hexdigest()=='c62df63e460313be5b330d02ee95735fb170f5e57f7211606bc145ce3c09f9a5'

def run(batch,w):
    assert 0<len(batch)<=200
    w.charge('input',sum(len(data) for name,data in batch),40*1024**2)
    with TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
        root=Path(tmp).resolve()
        cfg=root/'rustfmt.toml'
        cfg.write_bytes(b'')
        args=[]
        for name,data in batch:
            assert re.fullmatch('[a-zA-Z0-9._/-]+',name) and not name.startswith('/') and '..' not in Path(name).parts and data
            f=root/name
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_bytes(data)
            assert f.read_bytes()==data
            args.append(name)
        z=subprocess.run([exe,'--edition','2021','--emit','stdout','--config-path',cfg,'--color','never','--config','skip_children=true',*args],cwd=root,capture_output=True,timeout=60)
        w.charge('output',len(z.stdout)+len(z.stderr),80*1024**2)
        assert z.returncode in [0,1]
        banners=re.findall(rb'(?m)^'+re.escape(bytes(root))+rb'/([a-zA-Z0-9._/-]+):$',z.stdout)
        ok=z.returncode==0 and Counter(x.decode() for x in banners)==Counter(args)
        w['calls']+=1
        w['stderr']+=bool(z.stderr)
        if not ok:print('fail',len(batch),z.returncode,len(banners),args[0],args[-1])
        return ok

def inputs():
    path=Path(__file__).parent.parent/'variants569/main.log'
    assert sha256(path.read_bytes()).hexdigest()=='4d84510139f2859d2b601b37e31bd668468e686593c7bd30bdfed33fa63219db'
    manifest,limits=json.loads(path.read_text().split('json ')[1].splitlines()[0])
    a=Attached(*map(read_snapshot,REFS))
    S=dict(zip(a.atlas.paths,a.atlas.streams))
    return S,manifest,limits
def groups(S,M):
    specials=['crates/vepo-cli/src/lease/owner.rs','crates/vepo-core/src/store/drafts/pieces.rs','crates/vepo-cli/src/live.rs']
    for path in specials:
        group=[row for row in M if row[0]==path]
        assert len(group)==1
        yield group
    G=[]
    size=0
    for row in M:
        p,patterns,_=row
        if p in specials:continue
        n=sum(len(S[p][i][1]) for v in patterns for i in bits(v))
        if size+n>20000000:
            yield G
            G=[];size=0
        G.append(row)
        size+=n
    if G:yield G

def items(S,G,w):
    for p,patterns,events in G:
        assert SOURCE.fullmatch(p)
        seen={}
        for j,mask in enumerate(patterns):
            assert mask
            data=b''.join(S[p][t][1] for t in bits(mask))
            w.charge('bytes',len(data),20000000)
            if data not in seen:
                seen[data]=j
                yield f'v{j}/{p}',data
            else:w['equal']+=1
def main():
    S,M,L=inputs()
    assert len(L)==43995
    total=0
    for k,G in enumerate(groups(S,M)):
        w=Work()
        batch=[]
        ok=0
        for name,data in items(S,G,w):
            batch.append((name,data))
            if len(batch)==160:
                if run(batch,w):ok+=len(batch)
                batch=[]
        if batch and run(batch,w):ok+=len(batch)
        n=sum(len(q[1]) for q in G)
        print('group',k,len(G),n,ok,dict(w),flush=True)
        total+=n
    assert total==16300
if __name__=='__main__':main()
