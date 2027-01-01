from endpoint import *
from functools import reduce
from operator import and_
import sys,json
from pathlib import Path

def discover(new):
    sizes=sorted({0}|{m.bit_count() for m in new})
    if len(sizes)<2:return 0
    gap,h=max((y-x,y) for x,y in zip(sizes,sizes[1:]))
    return reduce(and_,(m for m in new if m.bit_count()>=h))

class Layout:
    def __init__(self,f):
        self.f=f
        self.U=f.U
        self.w=Counter()
    def use(self,k,n,limit=20000000):
        self.w[k]+=n
        if self.w[k]>limit:raise OverflowError(k)
    def delta(self,mask,rev):
        f=self.f
        minus,plus=(f.new,f.old) if rev else (f.old,f.new)
        score={b:0 for b in bits(f.U^mask)}
        self.use('incidence',len(minus)+len(plus)+len(score))
        for a,w in minus.items():
            if not a&mask:
                self.use('incidence',a.bit_count())
                for b in bits(a):score[b]+=w
        for b,w in plus.items():
            t=b&~mask
            if t and not (t-1)&t:score[t]-=w
        return score
    def extend(self,x,rev):
        y=self.U^x if rev else x
        seq=[x]
        while y!=self.U:
            score=self.delta(y,rev)
            y|=min(score,key=lambda b:(score[b],b))
            seq.append(self.U^y if rev else y)
        return seq
    def bridge(self,x):
        return self.extend(x,True)[::-1]+self.extend(x,False)[1:]
    def evaluate(self,p):
        self.use('incidence',len(p)*(len(self.f.old)+len(self.f.new)))
        return max(map(self.f.cost,p))
    def pack(self,C,b):
        p=C^b
        first,second=[],[]
        forced=0
        self.use('cut',len(self.f.a),10000000)
        for i,(a,n) in enumerate(zip(self.f.a,self.f.b)):
            if p&a and b&n:forced+=1
            elif p&a and n&~C:first.append((i,n&~C))
            elif b&n and a&~C:second.append((i,a&~C))
        return forced,first,second
    def solve(self):
        C=discover(self.f.new)
        answer=self.bridge(self.U)
        peak=self.evaluate(answer)
        if not C:return answer,0,peak,{}
        rows=[]
        for b in bits(C):
            low,_,_=self.pack(C,b)
            rows.append((low,b))
        bound=peak
        proof={}
        for low,b in sorted(rows):
            if low>=peak:break
            _,left,right=self.pack(C,b)
            used=set()
            pairs=[]
            for i,a in left:
                for j,n in right:
                    self.use('cut',1,10000000)
                    if a&n and j not in used:
                        pairs.append((i,j))
                        used.add(j)
                        break
            proof[b]=pairs
            v=low+len(pairs)
            bound=min(bound,v)
            if v<peak:
                x=C^b
                d=self.delta(x,False)
                e=min((z for z in d if z!=b),key=lambda z:(d[z],z),default=None)
                if e and d[e]<0:x|=e
                path=self.bridge(x)
                score=self.evaluate(path)
                if score<peak:answer,peak=path,score
        assert bound<=peak
        return answer,bound,peak,proof
if __name__=='__main__':
    for tag in tags:
        f=Family(tag)
        t=Layout(f)
        result=t.solve()
        p,low,high,proof=result
        q=max(p,key=f.cost)
        assert f.concrete(q)==high
        print(tag,discover(f.new).bit_count(),low,high,{b.bit_length():pairs for b,pairs in proof.items()},t.w,f.d.visits)
        Path(sys.argv[1],tag+'.json').write_text(json.dumps(result))
