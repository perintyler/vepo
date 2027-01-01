from selector578 import *
def main():
    p,C,J,x,y,u,v=endpoints()
    H,T=clean()[0]
    w=Work()
    for j,h in [(1425,1431),(1431,1425),(1426,1425),(1426,1431)]:
        R=C+soft(*p.chunks[j][2:4],True)+soft(*p.chunks[h][2:4],False)
        Q=[c for c in R if TRUE not in c]
        d,m=T[1<<H.index(j)]
        b={i:a^(m>>i&1==1) for i,a in x.items()}
        assert labels(p.chunks,b)[j] and labels(p.chunks,b)[h]
        S=simplify_units(Q,w)
        assert S
        pins,rows=S
        a=b|{abs(i):i>0 for i in pins}
        for step in range(100):
            row=next((c for c in rows if not satisfies(c,a)),None)
            if row is None:break
            z=next((i for i in row if simplify_units(rows+[(i,)],w)),None)
            assert z
            pins,rows=simplify_units(rows+[(z,)],w)
            a.update({abs(i):i>0 for i in pins})
        assert all(satisfies(c,a) for c in Q)
        l=labels(p.chunks,a)
        assert l[j] and not l[h]
        print('exception',j,h,step,[i for i in b if b[i]!=a[i]],(cost(p,a)-u-d)/p.a.total)
    print(dict(w))
if __name__=='__main__':main()
