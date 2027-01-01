from fixed239 import *
w=Work()
orders=cases=0
for m in range(2,7):
    for tail in product(range(2),repeat=m-1):
        word=(0,)+tail
        g,A,b,ph=build(word)
        d=len(ph)
        s=[1]*d
        f=Flow()
        orders+=1
        rows=[]
        for t in range(6):
            row=[0]*d
            for i in range(d):
                pin=1-i%2
                if t in ph[i]:
                    for offset in [-1,1]:
                        if (t+offset)%6 not in ph[i]:row[i]+=1-2*pin
                    for j in [(i-1)%d,(i+1)%d]:
                        if t in ph[j]:row[i]+=1-2*pin
                else:row[i]=3*(2*pin-1)
            rows.append(row)
        assert rows==A
        for n in range(1,m+1):
            P=forced(g,A,ph,n,word)
            assert evaluate(s,A*n,1,P)==predict(word,n,b)
            # Independently build the undirected active graph including time edges.
            V={(i,t)for i in range(d)for t in range(6*n)if t%6 in ph[i]}
            z=loss=0
            while V:
                C=set()
                Q=[V.pop()]
                while Q:
                    i,t=Q.pop()
                    C.add((i,t))
                    w.charge('cells',1)
                    for h in ((i,t-1),(i,t+1),((i-1)%d,t),((i+1)%d,t)):
                        if h in V:
                            V.remove(h)
                            Q.append(h)
                left,=[i%2 for i,t in C if t==0 and 5 not in ph[i]]
                right,=[i%2 for i,t in C if t==6*n-1 and 0 not in ph[i]]
                z+=1
                loss+=left!=right
            assert z==m and predict(word,n,b)==n*b+2*m-loss
            cases+=1
        v,p=cut(g,s,A*m,1,f)
        assert v==predict(word,m,b) and P==p
        w.charge('visits',f.arc_visits)
print(orders,cases,w)
