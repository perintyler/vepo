from cores933 import *
from model940 import join
E=Path(__file__).parent
class Reason:
    def __init__(self,hard,soft,w):
        self.w=w
        self.table=[(None,c) for c in sorted(hard)]
        self.table += [(j,c) for j in sorted(soft) for c in soft[j]]
        self.by=defaultdict(list)
        self.units=[]
        for j,(group,c) in enumerate(self.table):
            w.charge('clause',len(c),2000000)
            if len(c)<=1:self.units.append(j)
            for i in c:self.by[-i].append(j)
    def refute(self,skip):
        w=self.w
        w.charge('queries',1,1000)
        todo=self.units.copy()
        reason={}
        for j in todo:
            group,c=self.table[j]
            w.charge('scans',1+len(c))
            if group in skip or any(t in reason for t in c):continue
            free=[t for t in c if -t not in reason]
            if not free:
                used={j}
                pending=[-t for t in c]
                for t in pending:
                    k=reason[t]
                    if k in used:continue
                    used.add(k)
                    pending.extend(-s for s in self.table[k][1] if s!=t)
                trail=[k for k in reason.values() if k in used]+[j]
                w.charge('proof',len(trail),200000)
                proof=[self.table[k] for k in trail]
                check(proof)
                return proof
            if len(free)==1:
                t=free[0]
                reason[t]=j
                todo.extend(self.by[t])
        self.reason=reason
        return None


    def search(self,skip,seeds,d=0):
        if d>100:raise OverflowError('depth')
        self.w.charge('live',128)
        self.w.charge('search',1)
        if d:
            proof=self.refute(skip)
            if proof:
                return None,{j for j,c in proof if j is not None}
        fixed={abs(t):t>0 for t in self.reason}
        for seed in seeds:
            self.w.charge('fill',len(seed))
            x=seed|fixed
            for key,c in self.table:
                self.w.charge('test',len(c))
                if key not in skip and not valid(x,[c]):break
            else:return x,None
        t=next(i for i in c if abs(i) not in fixed)
        required=set()
        for v in [t,-t]:
            self.table.append((None,(v,)))
            self.units.append(len(self.table)-1)
            model,core=self.search(skip,seeds,d+1)
            self.table.pop()
            self.units.pop()
            if model is not None:return model,None
            required.update(core)
        self.w.charge('resolution',1)
        return None,required

def silent():
    # Three hard binary rows and the fourth soft give no unit clause.
    S=Reason({(1,2),(-1,2),(1,-2)},{9:[(-1,-2)]},Budget())
    assert not S.refute(set())
    assert S.search(set(),[{1:False,2:False}])==(None,{9})
    S=Reason(set(),{1:[(1,2),(1,-2)],2:[(-1,2),(-1,-2)]},Budget())
    assert not S.refute(set())
    assert S.search(set(),[{1:True,2:True}])==(None,{1,2})

class Metric:
    def __init__(self,a,b,F,obs,w,e,r):
        self.w,self.e=w,e
        self.a,self.b=a,b
        self.hard,self.soft,self.n=encode(a,b,F,set(),obs,False,w)
        self.S=Reason(self.hard,self.soft,w)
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
                ans,root=S.search(skip,seeds)
                if ans is not None:
                    paid=sorted(j for j in self.soft if not valid(ans,self.soft[j]))
                    assert len(paid)<=self.e and set(paid)<=skip
                    self.r['costs'].append(paid)
                    return {i:ans[i] for i in a}
                if not root:return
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
    silent()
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
