from rings239 import *
for m in range(2,11):
    word=[0]*(m-1)+[1]
    g,A,b,active=build(word)
    d=len(g.ids)
    s=[1]*d
    f=Flow()
    rows=[]
    for n in sorted({1,2,m-1,m,m+1}):
        val=predict(word,n,b)
        x=forced(g,A,active,n,word)
        assert evaluate(s,A*n,1,x)==val
        v,p=cut(g,s,A*n,1,f)
        assert v==val
        if n==m:assert p==x
        rows.append((n,v))
    if m==2:
        v,p,a,z=quotient(g,s,A,1,6,f)
        upper=bound(g,s,A,1,6,f,a,z)
        print('control',v,predict(word,6,b),upper)
    print(m,d,b,f.arc_visits,rows,flush=True)
mp=[2,3,5,7,11,13,17,19,23,29,31,37]
L=lcm(*mp)
a=sum(6*m-2 for m in mp)
print('joint',mp,L,a,sum(mp))
for m in mp:
    w=[0]*(m-1)+[1]
    g,A,b,active=build(w)
    x=forced(g,A,active,m,w)
    assert evaluate([1]*len(g.ids),A*m,1,x)==predict(w,m,b)
    print('factor',m,b,len(g.ids))
