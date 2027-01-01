from route_components import Route
from call_paths import insert

def supports(bits,local,weights,cap,w):
    block=set(bits)
    h=max(sorted(bits),key=weights.get)
    if sum(weights[i] for i in block-{h})>cap:
        raise OverflowError('light sum')
    minimal=set()
    prior={}
    seen=set()
    def visit(p,q,weight):
        if weight>cap or (p,q) in seen:return
        w.charge('nodes',1,200000)
        w.charge('incidences',len(p)+len(q),2000000)
        seen.add((p,q))
        w.charge('dominated',len(minimal))
        if any(s<=q for s in minimal):return
        for before,state in [(True,p),(False,q)]:
            for r,a,t in local:
                w.charge('row',1+len(r)+len(a)+len(t))
                if r<=state and not (a|t)&state:
                    for v in sorted((a|t)-q):
                        visit(p|{v},q|{v},weight)
                        if not before and v in block:
                            visit(p,q|{v},weight+weights[v])
                    return
        if insert(minimal,q,w):prior[q]=p
    visit(frozenset(),frozenset({h}),weights[h])
    return h,[(prior[q],q) for q in sorted(minimal,key=sorted)]

def distribute(h,cross,w):
    rows={frozenset({-h})}
    for p,q in cross:
        more=set()
        for i in sorted(q-{h}):
            for s in rows:
                w.charge('distribute',1,400000)
                w.charge('terms',len(s)+1,2000000)
                insert(more,s|{i},w)
        rows=more
    return sorted(tuple(sorted(s)) for s in rows)

def steps(block,target,h,cross):
    taken=block&target
    if h not in taken:return [taken] if taken else []
    for p,q in cross:
        if q<=target:return [s for s in (block&p,block&(q-p),taken-q) if s]
    return None

class CrossRoute(Route):
    @staticmethod
    def exclusions(bits,local,weights,cap,work):
        return distribute(*supports(bits,local,weights,cap,work),work)

    def leg(self,block,local,target,work):
        if local is None or not block&target:return super().leg(block,local,target,work)
        path=steps(block,target,*supports(block,local,self.weights,self.cap,work))
        assert path is not None
        return path
