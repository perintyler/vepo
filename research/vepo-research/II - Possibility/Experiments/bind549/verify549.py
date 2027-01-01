from refine549 import *
from helper548 import read_inventory

def verify():
    a,F,C,T,W,base=problem()
    p=Path(__file__).with_name('main.log')
    assert sha256(p.read_bytes()).hexdigest()=='4e38b43eb7001cd927c43b29c0c730f3c91fadf3dbb3f5a91110b2a279e419c2'
    x={abs(i):i>0 for i in json.loads(p.read_text().splitlines()[-1][11:])}
    assert all(satisfies(c,x) for c in C)
    v=objective(F,a.total,x)
    assert v==int(p.read_text().splitlines()[1].split()[1])
    print('difference',(v-int((p.parent.parent/'z3compare543/final.log').read_text().split('target ')[1].splitlines()[0]))/a.total)
    y=lift(a.atlas,{i:x[i] for i in a.source},a.archive)
    image=observe(a.atlas.paths,a.atlas.materialize(y),Work())
    S=dict(zip(a.atlas.paths,a.atlas.streams))
    w=Work()
    inv=read_inventory([S[p][t][1] for p,t,*_ in F]+list(image.values()),w)
    pred=Counter()
    actual=Counter()
    def add(out,p,info):
        names,uses=info
        out.update((p,ns,n,k) for ns,n,k,l,h in names)
        out.update((p,u) for u in uses)
    for (p,t,r,g,b,k),info in zip(F,inv):
        if p in image and (g==TRUE or x[abs(g)]==(g>0)):add(pred,p,info)
    for p,info in zip(image,inv[len(F):],strict=True):add(actual,p,info)
    assert pred==actual
    print('matched',sum(actual.values()),dict(w))
    for src,t,q,name,rows in data()[1]:
        h=S[src][t][0]
        if src not in image or h and x[a.atlas.rep[abs(h)]]!=(h>0):continue
        assert q in image and any(len(z)==4 and z[0]==q and z[2]==name for z in actual)
    print('drafts',[z for z in actual if len(z)==4 and z[0]=='crates/vepo-core/src/store/drafts.rs' and z[2] in ['Buffer','Buffers','Change','DraftHead','DraftReader']])
if __name__=='__main__':verify()
