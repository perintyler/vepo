from reduce_dd import *
def layout(graph,method):
    order0=[x for x,_ in order(graph,method)]
    neighbors={x:0 for x in order0}
    for a,b in graph:
        neighbors[-a]|=1<<b
        neighbors[b]|=1<<(-a)
    def loss(xs):
        seen=0
        touched=0
        out=[]
        for v in xs:
            seen|=1<<v
            touched|=neighbors[v]
            out.append((touched&~seen).bit_count())
        return out
    def price(xs):
        return sum(1<<(x+y) for x,y in zip(loss(xs),loss(xs[::-1])[-2::-1]))
    for _ in range(12):
        before=price(order0)
        for v in order0.copy():
            i=order0.index(v)
            rest=order0[:i]+order0[i+1:]
            order0=min([order0]+[rest[:j]+[v]+rest[j:] for j in range(len(order0))],key=price)
        if price(order0)==before: break
    print('layout',method,price(order0),max(loss(order0)),max(loss(order0[::-1])),order0)
    return order0
if __name__=='__main__':
    n,r,e=source(sys.argv[1])
    a,b,m=simplify(r,e,support(r+e))
    for style in ('file','degree','fill'):
        seq=layout(a+b,style)
        for mode in ('file','revfile'):
            solve_reduced.__globals__['order']=lambda graph,mode:[(i,0) for i in seq]
            res=solve_reduced(n,r,e,mode)
            if res: summary(res,n)
