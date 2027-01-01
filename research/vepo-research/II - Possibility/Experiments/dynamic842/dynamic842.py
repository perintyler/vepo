from factored_spectrum import *
from spectrum_circuit import UNIT
from preference_cores import simplify_units
from lift_constraints import components

class Dynamic(FactoredSpectrum):
    def __init__(self,args):
        self.work=w=Budget()
        self.arithmetic=Budget()
        self.size=len(args[-1])
        self.root=None
        self.counts={}
        rows,payments,flags=formula(*args,w)
        try:
            simple,visible,fixed,expand=reduce_formula(rows,set(flags),w)
        except Infeasible:
            return
        domain=set(map(abs,expand.values()))
        if len(visible)>8192 or len(domain)>16000:raise OverflowError('domain')
        self.names=sorted(visible)
        self.on={j for i,j in flags.items() if i in fixed}
        self.signs={j:expand[i] for i,j in flags.items() if i in expand}
        cost=Counter(expand[i] for i in payments if i in expand)
        recipe=Recipe(w)
        memo={}
        def literal(t):
            return recipe.label(UNIT,t).moved(cost[t])
        def descend(rows,D,t,depth):
            if depth>280:raise OverflowError('depth')
            w['depth']=max(depth,w['depth'])
            state=simplify_units([(t,),*rows] if t else rows,w)
            if state is None:return None
            pins,tail=state
            residual=frozenset(map(frozenset,tail))
            ans=visit(residual,depth)
            if ans is None:return
            w.charge('restore',len(D))
            ans=ans.moved(sum(cost[s] for s in pins))
            for s in sorted(pins):
                if abs(s) in visible:ans=recipe.label(ans,s)
            free=D-set(map(abs,pins))-{abs(s) for c in residual for s in c}
            for i in sorted(free):
                if i in visible:
                    w['free']+=1
                    ans=recipe.times(ans,recipe.plus(literal(-i),literal(i)))
                else:ans=ans.moved(min(cost[-i],cost[i]))
            return ans
        def visit(rows,depth):
            if not rows:return UNIT
            if rows in memo:
                w['hits']+=1
                return memo[rows]
            w.charge('memo',1,150000)
            w.charge('residual',sum(map(len,rows)),2000000)
            parts=list(components(rows,w))
            if len(parts)>1:
                w['splits']+=1
                ans=UNIT
                for part in parts:
                    child=visit(part,depth)
                    if child is None:
                        ans=None
                        break
                    ans=recipe.times(ans,child)
            else:
                freq=Counter(abs(i) for c in rows for i in c)
                D=set(freq)
                i=min(D,key=lambda k:(k not in visible,-freq[k],k))
                a,b=[descend(rows,D,t,depth+1) for t in (-i,i)]
                if a is None or b is None:ans=a or b
                elif i in visible:ans=recipe.plus(a,b)
                else:ans=min(a,b,key=lambda e:e.shift)
            memo[rows]=ans
            return ans
        root=descend(simple,domain,0,0)
        if root is None:return
        memo.clear()
        self.nodes=[None]
        self.circuit=Coefficients(self.arithmetic)
        self.root=Builder(self).factor(recipe,root.moved(len(payments&fixed)))
        self.counts=self.circuit.finish(Edge(self.root.gate,self.root.shift,0))
