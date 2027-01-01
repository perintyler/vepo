from endpoint import *
from pathlib import Path
import json,sys
from itertools import accumulate
from operator import or_
base=Path(__file__).resolve().parent.parent

class Chain(Family):
    def __init__(self,tag):
        super().__init__(tag)
        self.profile=json.loads((base/'bucket114'/(tag+'.json')).read_bytes())
        self.L=max(v for v,c,x in self.profile)
        self.w=Counter()
    def charge(self,k):
        self.w['terms']+=k
        assert self.w['terms']<=40000000
    def costs(self,path):
        assert len(path)==self.n+1 and not path[0] and path[-1]==self.U
        assert all(not a&~b and (a^b).bit_count()==1 for a,b in zip(path,path[1:]))
        self.charge(len(path)*(len(self.old)+len(self.new)))
        ans=[self.cost(x) for x in path]
        assert all(v<=s for s,(v,c,x) in zip(ans,self.profile))
        return ans
    def greedy(self,x,forward):
        path=[x]
        old,new=(self.old,self.new) if forward else (self.new,self.old)
        y=x if forward else self.U^x
        while y!=self.U:
            score={b:0 for b in bits(self.U^y)}
            self.w['choices']+=len(score)
            assert self.w['choices']<=1000000
            self.charge(len(old)+len(new))
            for m,v in old.items():
                if not m&y:
                    self.charge(m.bit_count())
                    for b in bits(m):score[b]+=v
            for m,v in new.items():
                rem=m&~y
                if rem and not rem&(rem-1):score[rem]-=v
            b=min(score,key=lambda j:(score[j],j))
            y|=b
            path.append(y if forward else self.U^y)
        return path
    def span(self,x):
        return self.greedy(x,False)[::-1]+self.greedy(x,True)[1:]
    def test(self):
        order=list(bits(self.U))
        paths=[list(accumulate(z,or_,initial=0)) for z in (order,order[::-1])]
        paths.extend([self.span(0),self.span(self.U)])
        paths.extend(self.span(x) for v,c,x in self.profile if v==self.L)
        scores=[self.costs(p) for p in paths]
        peak=[max(s) for s in scores]
        j=min(range(len(paths)),key=lambda i:(peak[i],sum(scores[i])))
        assert self.concrete(paths[j][scores[j].index(peak[j])])==peak[j]
        print(self.n,self.L,peak[:4],len(paths)-4,min(peak[4:]),peak[j],self.w,self.d.visits,flush=True)
        return paths[j],scores[j]
if __name__=='__main__':
    for tag in tags:
        f=Chain(tag)
        Path(sys.argv[1],tag+'.json').write_text(json.dumps(f.test()))
