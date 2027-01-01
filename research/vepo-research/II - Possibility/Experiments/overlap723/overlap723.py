from probe722 import *
def correction(left,right,both):
    result=combine(left,right,False)
    if not both:return result
    assert left and right
    n,s,v,w=result
    k,f,g,u=both
    assert v<=g and n>k
    ties=w-(u if g==v else 0)
    assert 1<=ties<=n-k and s-f>=(n-k)*v
    return n-k,s-f,v,ties

class Split:
    def __init__(self,a,mode):
        self.a=a
        self.w=Work()
        self.memo={}
        self.mode=mode
    def run(self,yes=set(),no=set()):
        a=self.a
        if a.bad or yes&no or no&a.on or not yes<=a.channels.keys()|a.on:return None
        pins=set()
        for j,i in a.channels.items():
            if j in yes:pins.add(i)
            if j in no:pins.add(-i)
        return times(atom(a.base),self.assign(a.V,frozenset(a.rows),pins,0))
    def assign(self,V,rows,pins,depth):
        w=self.w
        s=simplify_units(rows|{frozenset([p]) for p in pins},w)
        if not s:return None
        fixed,tail=s
        rest=frozenset(map(frozenset,tail))
        free=V-set(map(abs,fixed))-{abs(t) for c in rest for t in c}
        w.charge('fixed',len(fixed)+len(free))
        cost=self.a.cost
        value=atom(sum(cost[t] for t in fixed))
        for i in free:
            value=times(value,combine(atom(cost[i]),atom(cost[-i]),i not in self.a.visible))
        return times(value,self.visit(rest,depth+1))
    def visit(self,rows,depth):
        if depth>400:raise OverflowError("depth")
        if not rows:return atom(0)
        if rows not in self.memo:
            self.w.charge("states",1,150000)
            self.w.charge("cells",sum(map(len,rows)),2000000)
            self.memo[rows]=self.branch(rows,depth)
        return self.memo[rows]
    def branch(self,rows,depth):
        parts=list(components(rows,self.w))
        if len(parts)>1:
            result=atom(0)
            for part in parts:
                result=times(result,self.visit(part,depth+1))
                if not result:break
            return result
        freq=Counter(abs(t) for row in rows for t in row)
        V=set(freq)
        visible=self.a.visible & V
        def assign(pins):return self.assign(V,rows,pins,depth)
        pivot=min(visible or V,key=lambda i:(-freq[i],i))
        if visible and self.mode:
            candidates=sorted((i for i in V-visible if freq[i]>=freq[pivot]),key=lambda i:(-freq[i],i))
            if candidates:
                prop=Prop(rows,self.w)
                for i in candidates[:3]:
                    forced=[]
                    for h in (i,-i):
                        pins=prop.propagate([h])
                        if pins is None:return assign({-h})
                        q={j for j in pins if abs(j) in visible}
                        forced.append((len(q),h,q))
                    size,h,q=max(forced)
                    if size<2:continue
                    self.w.charge("cubes",1)
                    self.w.charge("widths",size)
                    a=assign(q)
                    b=assign({-h})
                    if not a or not b:return a or b
                    c=assign(q|{-h})
                    if c:self.w.charge("overlaps",1)
                    return correction(a,b,c)
        return combine(assign({pivot}),assign({-pivot}),not visible)

from pathlib import Path
import ast
def run(key,args):
    a=Reform(args)
    old=(Path(__file__).parent.parent/'probe722/scope.log').read_text()
    results=set()
    for mode in (1,0):
        ix=Split(a,mode)
        try:
            t=ix.run()
            assert t
            prefix='ok '+str(key)+' '
            for line in old.splitlines():
                if line.startswith(prefix):
                    assert ast.literal_eval(line[len(prefix):].split(" {")[0])==t
            print('ok',mode,key,t,dict(ix.w))
            results.add(t)
        except (OverflowError,RecursionError) as e:print('unknown',mode,key,str(e),dict(ix.w))
    assert len(results)<=1
if __name__=='__main__':
    for key,args in cases():run(key,args)
