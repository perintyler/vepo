from arity571 import *
from attached_rules import TRUE
from attached_inverse import satisfies,lift
from donor_response import labels
from overlap_cover import refine,extensions
from preference_cores import soft
from ordinal_diagram import address
from median_format import check
from byte_median import PATH

def clause(r,g,s,I):
    for body in [{s},set(I)]:
        row=({-r,-g}|body)-{-TRUE}
        if TRUE not in row and not any(-i in row for i in row):
            yield tuple(sorted(row))

def clauses(F,rules):
    out=set()
    for j,q,name,n,bare,J,K in rules:
        _,_,r,g,_,_=F[j]
        assert J and all(F[i][0]==q for i in J)
        s,={F[i][2] for i in J}
        out.update(clause(r,g,s,[F[i][3] for i in J]))
    return sorted(out)
def prepare():
    p,R=build()
    path=Path(__file__).parent.parent/'arity571/main.log'
    assert sha256(path.read_bytes()).hexdigest()=='1f536c9f9243d22851eb94a1263e2a4b5772ba6dd63caffed55f58fe96ed2985'
    info,rules,alarms=json.loads(path.read_text().split('json ')[1])
    assert len(rules)==2375
    return p,R,info,rules

def solve(p,C,second=False):
    F=p.chunks
    n=p.a.total
    base=sum(b*min(v,n-v) for *_,b,v in F)
    T=[soft(r,g,2*v>n) for _,_,r,g,b,v in F if 2*v!=n]
    W=[b*abs(2*v-n) for *_,b,v in F if 2*v!=n]
    w=Work()
    try:
        Q,v,k,y=refine(C,T,W,w)
        print('groups',len(Q),k,len(y),'mean',(base+v)/n)
        if second:
            from overlap_cover import hit
            assert k==2
            W2=[u*(1+len(W))+int(j in y) for j,u in enumerate(W)]
            u,ways,Y=hit(Q,W2,w)
            assert ways==1 and set(Y)!=set(y) and sum(W[i] for i in Y)==v
            print('alternative',sorted(set(y)-set(Y)),sorted(set(Y)-set(y)))
            y=Y
        fixed,I=extensions(p.a.source|p.a.gates.keys(),C,T,y,w)
        print('extension',len(fixed),I[0])
        if I[0]:
            x=fixed|address(I,0,w)
            assert all(satisfies(row,x) for row in C)
            assert sum(b*(n-v if t else v) for (*_,b,v),t in zip(F,labels(F,x)))==base+v
            return base+v,k,x,I[0],fixed
    finally:print('work',dict(w))

def donor(p,state):
    from attached_inverse import invert
    a=p.a
    image=observe(a.atlas.paths,state,Work())
    x,_=invert(a.atlas,image,a.source,a.rules,a.archive,Work())
    for i,u in a.gates.items():x[i]=satisfies(u,x)
    return x

def main():
    p,R,info,rules=prepare()
    small=[row[:7] for row in json.loads((Path(__file__).parent.parent/'arity571/main.log').read_text().split('json ')[1])[2] if row[-1]]
    assert len(small)==2
    C=p.clauses
    D=[donor(p,state) for state in [p.old,p.new]]
    previous=None
    total=0
    for tag,L in [('first',rules),('second',rules)]:
        rows=clauses(p.chunks,L)
        assert all(satisfies(c,x) for c in rows for x in D)
        print('case',tag,len(rows),sum(c in C for c in rows))
        solved=solve(p,C+rows,tag=='second')
        if not solved:continue
        U,k,x,count,fixed=solved
        live=labels(p.chunks,x)
        missing=[j for j,q,name,n,bare,J,K in rules if live[j] and not any(live[i] for i in J)]
        if previous is None:previous=U
        print('lost',len(missing),'increase',(U-previous)/p.a.total)
        if solved:
            assert not missing and k==2
            total+=count
            full=lift(p.a.atlas,{i:x[i] for i in p.a.source},p.a.archive)
            image=observe(p.a.atlas.paths,p.a.atlas.materialize(full),Work())
            idx=p.a.rank(image)
            assert p.a.select(idx)==(image,full)
            print('image',len(image),sum(map(len,image.values())),fingerprint(image))
            print('repairs',[live[i] for i in [429,413,424,725,732,744]])
            pred=Counter((p.chunks[j][0],t,tuple(path),arity) for j,rows in enumerate(info) if live[j] for t,path,arity in rows)
            got=Counter((src,t,path,arity) for src,rows in zip(image,read_inventory(list(image.values()),Work())) for t,path,arity in rows)
            print('parsed',sum(got.values()),sum((pred-got).values()),sum((got-pred).values()))
            print('formatter',check(p.projections,PATH,image))
            print('json',json.dumps([U,count,sorted(i if v else -i for i,v in x.items())]))
    print('count',total)
if __name__=='__main__':main()
