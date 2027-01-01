from forget730 import *
import forget730
forget730.RSS=300

def visible(rows):
    return {abs(t) for c in rows for t in c if abs(t)>TRUE}

class Engine:
    def __init__(self,w,growth=3):
        self.w=w
        self.memo={}
        self.growth=growth
    def reduce(self,rows):
        hidden={abs(t) for c in rows for t in c if abs(t)<TRUE}
        if not hidden:return rows
        buckets=defaultdict(set)
        rows=set(rows)
        for c in rows:
            for t in c:buckets[t].add(c)
        def score(i):
            a,b=len(buckets[i]),len(buckets[-i])
            return a*b,a+b,i
        while hidden:
            self.w.charge('score',len(hidden))
            size,length,v=min(map(score,hidden))
            if size>length+self.growth:break
            hidden.remove(v)
            a,b=buckets[v].copy(),buckets[-v].copy()
            for c in a|b:
                rows.remove(c)
                for t in c:buckets[t].remove(c)
            for x in a:
                for y in b:
                    self.w.charge('pairs',len(x)+len(y))
                    c=(x|y)-{v,-v}
                    if not c:return None
                    if c in rows or any(-j in c for j in c):continue
                    self.w.charge("generated",1+len(c),2000000)
                    rows.add(c)
                    for t in c:buckets[t].add(c)
        return frozenset(rows)
    def run(self,V,rows,pins=frozenset(),depth=0):
        if depth>400:raise OverflowError("depth")
        w=self.w
        s=simplify_units(rows|{frozenset([t]) for t in pins},w)
        if s is None:return 0
        fixed,tail=s
        free=len(V)-sum(abs(t)>TRUE for t in fixed)
        rows=frozenset(map(frozenset,tail))
        while rows:
            rows=self.reduce(rows)
            if rows is None:return 0
            if not any(len(c)==1 for c in rows):break
            s=simplify_units(rows,w)
            if s is None:return 0
            fixed,tail=s
            rows=frozenset(map(frozenset,tail))
            free-=sum(abs(t)>TRUE for t in fixed)
        free-=len(visible(rows))
        assert free>=0
        return self.visit(rows,depth)<<free
    def visit(self,rows,depth):
        if not rows:return 1
        if rows not in self.memo:
            if not len(self.memo)%128:guard()
            self.w.charge("cache",sum(len(c)+1 for c in rows),2000000)
            self.w.charge("states",1,150000)
            parts=list(components(rows,self.w))
            if len(parts)>1:
                r=1
                for c in parts:
                    r*=self.visit(c,depth)
                    if not r:break
            else:
                freq=Counter(abs(t) for c in rows for t in c)
                V={i for i in freq if i>TRUE}
                if V:
                    bonus=Counter()
                    for c in rows:
                        if len(c)!=2:continue
                        i,j=sorted(map(abs,c))
                        if i<TRUE<j:bonus[j]+=freq[i]
                    v=min(V,key=lambda i:(-freq[i]-bonus[i],i))
                    r=sum(self.run(V,rows,{t},depth+1) for t in [v,-v])
                else:
                    i=min(freq,key=lambda i:(-freq[i],i))
                    r=int(any(self.run(V,rows,{t},depth+1) for t in [i,-i]))
            self.memo[rows]=r
        return self.memo[rows]

def solve(args,w):
    s=assemble(args,w)
    if not s:return 0
    V,rows,_=s
    return Engine(w).run(V,rows)
def trial(key,args):
    gc.collect()
    w=Work()
    try:
        n=solve(args,w)
        assert n>0
        prev=Path(__file__).parent.parent
        for l in (prev/'moments729/scope.log').read_text().splitlines():
            if l.startswith('ok '+str(key)+' '):assert n==ast.literal_eval(l[l.rindex('('):])[0]
        for l in (prev/'forget730/scope.log').read_text().splitlines():
            if l.startswith('ok '+str(key)+' '):assert n==int(l.split()[-1])
        print("ok",key,dict(w),n)
    except (OverflowError,RecursionError) as e:print("unknown",key,str(e),dict(w))
if __name__=='__main__':
    from scope719 import cases
    for key,args in cases():trial(key,args)
