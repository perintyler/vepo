from resolve445 import *
def pareto(points):
    out=[]
    for x,y in sorted(set(points)):
        if not out or y<out[-1][1]:out.append((x,y))
    return tuple(out)
def frontier(t,mask,L):
    r=sum(t.planes[0][:0])
    for row in t.planes:
        for z in row:r|=z
    def tree(d,r,unread):
        if not d or not r or not unread:return Z
        L.charge("states",1,200000)
        ans=[]
        p,q=t.weight(r)
        for bit in bits(unread):
            h=((p,q),)
            for part in t.cols[bit.bit_length()-1]:
                if part&d and part&r:
                    v=tree(part&d,part&r,unread^bit)
                    L.charge("sums",len(h)*len(v))
                    if len(h)*len(v)>200000:raise OverflowError("labels")
                    h=pareto((x+a,y+b) for x,y in h for a,b in v)
            ans.extend(h)
        return pareto(ans)
    return tree(mask,r,(1<<t.n)-1)
def main():
    ts,order,L=load()
    x=get("joint438")
    t=ts[4]
    W=Work()
    for k,u,v in [(538,245,253),(294,268,271)]:
        mask=t.old^t.mask(s for s in x[:k] if len(s)==4)
        H=frontier(t,mask,W)
        assert hull(H)==t.value(mask)
        rows=[(p-H[0][0],q-H[-1][1]) for p,q in H]
        print(k,len(H),rows[:12],sum(a<=u and b<=v for a,b in rows),dict(W))
if __name__=="__main__":main()
