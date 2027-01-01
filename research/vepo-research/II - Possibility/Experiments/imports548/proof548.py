from imports548 import *
from attached_inverse import invert

def data():
    p=Path(__file__).with_name('main.log')
    assert sha256(p.read_bytes()).hexdigest()=='e013e892e0e82d4fe6c9ffdda5e3fc84d88c4e47f8190cad5c6d2385ad0fc63f'
    R,P=json.loads(p.read_text().splitlines()[-1][5:])
    return list(map(tuple,R)),P

def main():
    a,F,C,T,W,base=instance()
    image,x,I,fixed,lost=solve(a,C,T,W)
    R,P=data()
    old,new=map(read_snapshot,REFS)
    w=Work()
    for state in (old,new):
        files=observe(a.atlas.paths,state,w)
        y,_=invert(a.atlas,files,a.source,a.rules,a.archive,w)
        for i,args in a.gates.items():y[i]=satisfies(args,y)
        assert all(satisfies(c,y) for c in C+R+[c for c,r in rules()])
        print('donor',len(files))
    p='crates/vepo-direct/src/drafts.rs'
    q='crates/vepo-core/src/store/drafts.rs'
    names=modules(old)|modules(new)
    inv={v:k for k,v in names.items()}
    print('module',inv[p],inv[q])
    print('present',p in image,q in image)
    targets=set()
    for src,t,dst,name,rows in P:
        if src==p and dst==q and any(not satisfies(c,x) for c in rows):
            targets.add(name)
            print(name,[(c,[fixed.get(abs(i)) for i in c]) for c in rows if not satisfies(c,x)])
    for tag,d in [('new',new),('winner',image)]:
        invs=read_inventory([d[p],d[q]],w)
        for u in invs[0][1]:
            try:paths=expand(u)
            except ValueError:continue
            if any(endpoint(z,inv[p],names) in {(q,name) for name in targets} for z in paths):
                print(tag,'use',u[:280])
        print(tag,'declared',[(k,n) for ns,n,k,l,h in invs[1][0] if n in targets])
        print(tag,'tokens',[(name,len(re.findall(rb'\b'+name.encode()+rb'\b',d[q]))) for name in sorted(targets)])
if __name__=='__main__':main()
