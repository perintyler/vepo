from menus import menu
from closure import Work,ranked
from pathlib import Path
import sys,json
from dataclasses import asdict
here=Path(__file__).resolve().parent
base=here.parent
sys.path.extend(str(base/d) for d in ['closure13','sensitivity18'])
from graph import from_edges,inputs,members,residual,support
from inputs import source
from model import instance

def width(up):
    singles={i for i in up if all(i==j or not up[j]>>(i-1)&1 for j in members(up[i]))}
    edges={i:sorted((set(members(up[i]))&singles)-{i}) for i in singles}
    matching={}
    def augment(x,touched):
        for y in edges[x]:
            if y in touched: continue
            touched.add(y)
            if y not in matching or augment(matching[y],touched):
                matching[y]=x
                return True
        return False
    for i in sorted(singles): augment(i,set())
    return len(singles)-len(matching),sum(map(len,edges.values()))

def certify(q,f,g,credit):
    assert q.low&~q.high==0
    for c in f:
        assert any((q.low>>(v-1)&1) if v>0 else not (q.high>>(-v-1)&1) for v in c)
    lower=sum(x for j,x in enumerate(g) if (q.low if x>=0 else q.high)>>j&1)
    assert lower==q.guaranteed and lower+credit*q.optional.bit_count()==q.reward

def frames():
    for name,f,g,_ in inputs():
        yield name,f,g
    n,r,e=source(sys.argv[1])
    _,_,_,g,*_=instance(sys.argv[1])
    yield 'relative',r+e,g

def main():
    total=calls=0
    rows=[]
    for name,f,g in frames():
        n=len(g)
        up,scans=from_edges(f,n)
        assert not residual(f,up)
        dim,edges=width(up)
        active=sum(1<<(i-1) for i in support(f))
        work=Work()
        s,x=ranked(g,f,work=work)[0]
        total+=work.arc_visits
        calls+=work.subproblems
        print(name,'n',n,'active',active.bit_count(),'width',dim,'incident',dim-n+active.bit_count(),'comparabilities',edges,'point',s)
        for credit in [1,10,100,1+sum(map(abs,g))]:
            data=[]
            for anchor in [None,x]:
                assert total<30000000 and calls<200
                wk=Work(max_visits=30000000-total,max_subproblems=200-calls)
                q=menu(g,f,credit,anchor=anchor,work=wk)
                total+=wk.arc_visits
                calls+=wk.subproblems
                certify(q,f,g,credit)
                if anchor is not None: assert not (q.low&~x or x&~q.high)
                data.append([q.reward,q.guaranteed,q.optional.bit_count(),(q.optional&active).bit_count(),wk.arc_visits])
                rows.append([name,credit,anchor,asdict(q)])
            assert data[0][0]>=data[1][0]
            if credit>sum(map(abs,g)): assert data[0][2]==dim
            print('credit',credit,*data)
    print('arc visits',total,'calls',calls)
    Path(sys.argv[2]).write_text(json.dumps(rows)+'\n')
if __name__=='__main__': main()
