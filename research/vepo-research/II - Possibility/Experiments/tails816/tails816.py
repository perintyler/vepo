from face815 import *
from marginals803 import meet,join,move

def compile_face(z,w,A=1,B=1):
    off,price=prices(z,w)
    order,_=reachable(z,z.root,w)
    scores={0:0};keep={};power={}
    def score(e):
        return scores[e.proof]+A*e.shift-B*price(e.bits)
    for p in order:
        op,x,y=z.nodes[p]
        if op=='power':
            shift=tied=val=0
            w.charge("group",len(x))
            for a,b in x:
                s,t=-B*price(a),A*y-B*price(b)
                shift+=int(s<t)*y
                tied+=s==t
                val+=max(s,t)
            scores[p]=val
            power[p]=(shift,tied,y)
        elif op=='add':
            top=scores[p]=max(score(x),score(y))
            keep[p]=[e for e in (x,y) if score(e)==top]
        else:
            scores[p]=scores[x.proof]+scores[y.proof]
    best=score(z.root)-B*off
    order,uses=reachable(z,z.root,w,keep)
    w['retained']=len(order)
    done={0:{0:1}}
    for p in order:
        op,x,y=z.nodes[p]
        row=done[p]={}
        def add(d,n):
            if d not in row:w.charge("states",1,2000000)
            row[d]=bounded(row.get(d,0)+n)
        if op=='power':
            shift,tied,step=power[p]
            if not step:add(shift,1<<tied)
            else:
                for j in range(tied+1):add(shift+step*j,comb(tied,j))
            continue
        if op=='add':
            for e in keep[p]:
                w.charge("extend",len(done[e.proof]))
                for i,n in done[e.proof].items():add(i+e.shift,n)
        else:
            a,b=done[x.proof],done[y.proof]
            w.charge('pairs',len(a)*len(b))
            for i,n in a.items():
                for j,m in b.items():add(i+j,n*m)

    return scores,done

def layers(z,w,A=1,B=1):
    assert B>0
    scores,known=compile_face(z,w,A,B)
    w['covered']=len(known[z.root.proof])
    off,price=prices(z,w)
    memo={}
    def visit(p,d,depth):
        if depth>300:raise OverflowError("tail depth")
        w.charge("demand",1)
        if d in known.get(p,{}):
            w.charge("covered_calls",1)
            k=A*d-scores[p]
            assert k%B==0
            return k//B,known[p][d]
        if p in memo and d in memo[p]:return memo[p][d]
        w.charge("memo",1,2000000)
        op,x,y=z.nodes[p]
        if op=='power':
            w.charge('power_rows',1+len(x),2000000)
            row=choose(x,y,range(0,len(x)*y+1,y or 1),price,w)
            memo[p]={i:(v,n) for i,(v,n,m) in row.items()}
            return memo[p][d]
        best=None
        if op=='add':
            for e in (x,y):
                if z.circuit._weight(e,d):
                    w.charge('extra',1)
                    best=meet(best,move(visit(e.proof,d-e.shift,depth+1),price(e.bits)))
        else:
            for k,_,_ in z.circuit._blocks(x,y,d,w):
                best=meet(best,join(visit(x.proof,k,depth+1),visit(y.proof,d-k,depth+1)))
        assert best
        memo.setdefault(p,{})[d]=best
        return best
    off+=price(z.root.bits)
    return {d:move(visit(z.root.proof,d-z.root.shift,0),off) for d in z.counts}
