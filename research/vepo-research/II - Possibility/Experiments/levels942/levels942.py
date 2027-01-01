from cores933 import *
from model940 import join
E=Path(__file__).parent
class Metric:
    def __init__(self,a,b,F,obs,w,e,r):
        self.w,self.e=w,e
        self.a,self.b=a,b
        self.hard,self.soft,self.n=encode(a,b,F,set(),obs,False,w)
        self.S=System(self.hard,self.soft,w)
        self.r=r
        r['costs']=[]
    def find(self,pins):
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
                rows=self.hard|{c for j in self.soft if j not in skip for c in self.soft[j]}
                S.w.charge('models',1)
                ans=Models(set(seeds[0]),rows,seeds,S.w).find(pins)
                if ans is not None:
                    paid=sorted(j for j in self.soft if not valid(ans,self.soft[j]))
                    assert len(paid)<=self.e and set(paid)<=skip
                    self.r['costs'].append(paid)
                    return {i:ans[i] for i in a}
                root=self.soft.keys()-skip
            if len(skip)<self.e:
                for j in sorted(root):
                    ans=visit(skip|{j})
                    if ans is not None:return ans
        result=visit(frozenset())
        del S.table[-len(pins):]
        del S.units[-len(pins):]
        return result

def quotient(a,b,F,obs,initial,e,r):
    w=r['work']
    V=set(a)
    m=r['atoms']=len(initial)
    assert m>0
    M=Metric(a,b,F,obs,w,e,r)
    buckets=[list(initial)]
    keep=r['models']=[]
    merge=r['merged']=[]
    while True:
        unresolved=[j for j,s in enumerate(buckets) if len(s)>1]
        if not unresolved:break
        j=max(unresolved,key=lambda j:len(buckets[j]))
        row=buckets[j]
        p,q=min(row[0]),min(row[1])
        w.charge('pairs',1,1024)
        for sign in [1,-1]:
            w.charge('calls',1)
            x=M.find({lit(p,a)*sign,-lit(q,a)*sign})
            if x is not None:break
        if x is None:
            merge.append((p,q))
            row[0]=row[0]|row[1]
            del row[1]
            continue
        w.charge('words',(max(V)+63)//64,200000)
        keep.append(hex(sum(1<<i for i in V if x[i])))
        new=[]
        for subset in buckets:
            left,right=[],[]
            for group in subset:
                w.charge('split',len(group))
                i=min(group)
                assert all((x[t]==a[t])==(x[i]==a[i]) for t in group)
                (left if x[i]==a[i] else right).append(group)
            new.extend(r for r in (left,right) if r)
        assert len(new)>len(buckets)
        buckets=new
    assert w['pairs']<=m-1
    blocks=sorted((sorted(z) for z, in buckets),key=lambda a:(-len(a),a))
    r['blocks']=blocks
    return blocks


def test():
    count=0
    for family in range(256):
        good={j for j in range(8) if family>>j&1}
        if not {0,3}<=good:continue
        x=[{i:bool(j>>(i-1)&1) for i in (1,2,3)} for j in range(8)]
        F={tuple(-lit(i,z) for i in z) for j,z in enumerate(x) if j not in good}
        obs={1:(1,),2:(2,)}
        if family&16:obs[3]=(3,)
        for e in range(3):
            blocks=quotient(x[0],x[3],F,obs,[{1},{2}],e,dict(work=Budget()))
            possible=any((a^z).bit_count()+(b^z).bit_count()<=2+e for a in good for b in good for z in good
                         if labels(x[a],obs)==labels(x[0],obs) and labels(x[b],obs)==labels(x[3],obs) and (z&3) in (1,2))
            assert (len(blocks)==2)==possible
            count+=1
    print(json.dumps(dict(test=count)))
if __name__=='__main__':
    test()
    r,a,b,F,obs,B=next(z for z in panels() if z[0]['both'])
    sem=json.loads((E.parent/'semantic938/main.log').read_text().splitlines()[-1])
    initial=max(lifetime(a,b,F,Budget())[0].values(),key=len)
    parts=[set(s)&set(initial) for s in sem['blocks'] if set(s)&set(initial)]
    assert len(initial)==114 and len(parts)==19
    prior=[initial]
    for e in [1,2,3]:
        w=Budget()
        w.charge('live',128)
        r=dict(e=e,work=w)
        try:
            blocks=quotient(a,b,F,obs,parts,e,r)
            assert all(any(set(s)<=set(t) for t in prior) for s in blocks)
            prior=blocks
        except OverflowError as exc:r['error']=str(exc)
        print(json.dumps(r,sort_keys=True),flush=True)
