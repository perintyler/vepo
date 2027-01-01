from sparse443 import *
def cuts(data,L):
    constraints=[]
    for k,((rows,X,Y),m) in enumerate(data):
        assert m<=1516
        # The static supported minimum changes slope only on these knots.
        for t in sorted(set(chain.from_iterable(knots(h) for h in rows.values()))):
            u,v=t.denominator-t.numerator,t.numerator
            L.charge("terms",sum(map(len,rows.values())))
            costs={n:evaluate(h,u,v) for n,h in rows.items()}
            need=sum(costs.values())-u*X-v*Y
            if need>0:constraints.append((k,costs,need))
    return constraints

def candidates(C,cap,L):
    def branch(C,used,left):
        L.charge("nodes",1,200000)
        if not C:
            yield used
            return
        if len(used)>=cap:return
        required=set()
        order={}
        for k,c,q in C:
            g=[(c[n],n) for n in left if c.get(n)]
            L.charge("checks",len(g))
            room=cap-len(used)
            g.sort(reverse=True)
            upper=sum(v for v,n in g[:room])
            if upper<q:return
            extra=g[room][0] if room<len(g) else 0
            for v,n in g[:room]:
                if upper-v+extra<q:required.add(n)
                order[n]=order.get(n,0)+1
        if len(required)+len(used)>cap:return
        n=max(order,key=lambda n:(order[n],n))
        add=required or {n}
        rest=left-add
        new=[]
        for k,c,q in C:
            gap=q-sum(c.get(x,0) for x in add)
            if gap>0:new.append((k,c,gap))
        yield from branch(new,used|add,rest)
        if not required:yield from branch(C,used,rest)
    yield from branch(C,set(),set().union(*(q.keys() for _,q,_ in C)))

def works(data,selected,L):
    for k,((rows,X,Y),m) in enumerate(data):
        h={n:H for n,H in rows.items() if n not in selected}
        if enough(h,X,Y,L,set())[0]>0:return k
    return None
def main():
    ts,order,L=load()
    data=list(budgets(ts,get("joint438"),L))
    W=Work()
    C=cuts(data,W)
    print("cuts",len(C),sorted(set(k for k,c,v in C)),dict(L),flush=True)
    for cap in range(16,20):
        first=0
        for s in candidates(C,cap,W):
            first+=1
            k=works(data,s,W)
            print("check",cap,sorted(s),k,flush=True)
            if k is None:
                print("winner",len(s),dict(W))
                return
            if first>=10:break
        print("cap",cap,first,dict(W))
    print("control",works(data,{4,5,6,7,8,10,11,12,13,14,15,16,22,24,25,27,46,55,58},W),dict(W))
if __name__=="__main__":main()
