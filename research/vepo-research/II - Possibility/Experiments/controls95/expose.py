from ctrl import *
d,g,r,p,H,E,F=load()
_,_,_,a,*_=json.loads((base/'simul92/pred.json').read_bytes())
w=Counter()
def search(u,k):
    if u<=1:return 0
    j,l,h=d.node[u]
    if h:return bit(j)|search(h,k)
    return search(l,k)
for i,k,extra in [(244,8,[30,51,60]),(244,10,[30,51,60]),(634,8,[35,60,149]),(2206,8,[104,121,133]),(2832,0,[60,111,121,133])]:
    val=1
    for b in extra:val=d.op(val,p[i][bit(b)],False)
    for j,t in enumerate([15,23,77,95]):
        c=k>>j&1
        val=d.op(val,d.mk(t,1-c,c),False)
    if i==2832:val=d.op(val,d.mk(79,0,1),False)
    assert val
    x=(1<<d.n)-1
    while val>1:
        j,l,h=d.node[val]
        if not h:x^=bit(j)
        val=h or l
    w['visits']+=sum(map(len,g))
    assert w['visits']<10000000
    A=d.value(x,a)
    B=direct(x,i,g,[x[1] for x in r])
    print(i,k,'zero',labels(((1<<d.n)-1)^x),'M',labels(B&~A),'F',labels(H&~B),'extra',labels(A&~H&~B))
print(w)
