from learn943 import *
from call_paths import insert
from itertools import product
E=Path(__file__).parent

class Guard(Budget):
    def charge(self,key,n,limit=40000000):
        if key=='scans':self.globalwork.charge('scans',n)
        if key=='clause':self.globalwork.charge('incidence',n,2000000)
        super().charge(key,n,limit)

def project(paid,n):
    s=set()
    for j in paid:
        i=(j-1)%n+1
        s.add(-i if i in s else i)
    assert len(s)==len(paid)
    return frozenset(s)

class Shared(Metric):
    def supports(self,pins):
        family=set()
        S=self.S
        for t in sorted(pins):
            S.units.append(len(S.table))
            S.table.append((None,(t,)))
        seen=set()
        def visit(skip):
            if skip in seen:return
            seen.add(skip)
            used=set(skip)
            root=None
            count=len(skip)
            while True:
                proof=S.refute(used)
                if not proof:break
                core={j for j,c in proof if j is not None}
                count+=1
                if not core or count>self.e:return
                used.update(core)
                if root is None or len(core)<len(root):root=core
            if not root:
                a,b,n=self.a,self.b,self.n
                ids={j-n for j in skip if j<=2*n}
                other={j-2*n for j in skip if j>2*n}
                seeds=[join(toggle(a,other),toggle(z,other),toggle(b,ids)) for z in (a,b)]
                ans,root=S.search(skip,seeds)
                if ans is not None:
                    paid=sorted(j for j in self.soft if not valid(ans,self.soft[j]))
                    assert len(paid)<=self.e and set(paid)<=skip
                    self.r['costs'].append(paid)
                    insert(family,project(paid,n),S.w)
                    return
                if not root:return
            if len(skip)<self.e:
                for j in sorted(root):
                    visit(skip|{j})
        result=visit(frozenset())
        del S.table[-len(pins):]
        del S.units[-len(pins):]
        return family


def available(sets,weights,w):
    allvec={frozenset()}
    for options in sets:
        for u in sorted(allvec,key=sorted):
            for v in options:
                w.charge('joins',1)
                if len(u|v)<=3:
                    allvec.add(u|v)
                    if len(allvec)>20000:raise OverflowError('combined')
    solutions=[]
    for u in allvec:
        w.charge('compare',sum(map(len,sets)))
        fixed=[j for j,s in enumerate(sets) if not any(v<=u for v in s)]
        solutions.append((sum(weights[j] for j in fixed),sorted(u),fixed))
    return sorted(solutions)

def controls():
    # Four bits, first pair forced opposing, two alternate temporary supports.
    a=dict.fromkeys(range(1,5),False)
    b=toggle(a,{1,2})
    obs={1:(1,),2:(2,),3:(3,),4:(4,)}
    F={(-1,2,3,4),(1,-2,3,4)}
    M=Shared(a,b,F,obs,Budget(),3,{})
    f=M.supports({1,-2})
    assert f=={frozenset([3,-3]),frozenset([4,-4])}
    for u in range(16):
        z={i:bool(u>>(i-1)&1) for i in a}
        if z[1] and not z[2] and valid(z,F):
            t=project([i+off for i in (3,4) if z[i] for off in (4,8)],4)
            assert any(v<=t for v in f)
    cost=available([f,{frozenset({3,-3})},{frozenset({4,-4})}],[1,1,1],Budget())
    assert cost[0][0]==1

def main():
    controls()
    r,a,b,F,obs,B=next(z for z in panels() if z[0]['both'])
    sem=json.loads((E.parent/'semantic938/main.log').read_text().splitlines()[-1])
    initial=set(max(lifetime(a,b,F,Budget())[0].values(),key=len))
    parts=[sorted(set(s)&initial) for s in sem['blocks'] if set(s)&initial]
    assert len(initial)==114 and len(parts)==19 and len(parts[0])==43
    p=parts[0][0]
    w=Budget()
    hard,soft,n=encode(a,b,F,set(),obs,False,w)
    families=[set() for s in parts[1:]]
    for sign in [1,-1]:
        globalwork=Budget()
        for j,s in enumerate(parts[1:]):
            work=Guard()
            work.globalwork=globalwork
            m=Shared.__new__(Shared)
            m.a,m.b,m.n,m.hard,m.soft,m.e=a,b,n,hard,soft,3
            m.r=dict(costs=[])
            m.S=Reason(hard,soft,work)
            r=dict(part=s,sign=sign,work=work)
            try:
                f=m.supports({sign*lit(p,a),-sign*lit(s[0],a)})
                r.update(sets=sorted(map(sorted,f)),paid=m.r['costs'])
                for t in sorted(f,key=sorted):insert(families[j],t,w)
            except OverflowError as exc:
                r['error']=str(exc)
                print(json.dumps(r,sort_keys=True),flush=True)
                return
            print(json.dumps(r,sort_keys=True),flush=True)
    out=available(families,[len(s) for s in parts[1:]],w)
    w.charge('retained',sum(len(u)+len(z) for _,u,z in out),2000000)
    costs=[]
    for e in range(4):
        here=[(v+43,u,z) for v,u,z in out if len(u)<=e]
        costs.append([row for row in here if row[0]==here[0][0]])
    print(json.dumps(dict(levels=costs,count=len(out),work=w),sort_keys=True))
if __name__=='__main__':main()
