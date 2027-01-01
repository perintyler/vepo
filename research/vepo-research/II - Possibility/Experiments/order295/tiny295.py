from order295 import *
a='crates/test/src/lib.rs'
b,c=children(a,'x')
T={b'm':['x'],b'g':[],b'v':[]}
n=0
for pre,post in product(range(2),repeat=2):
    D=[{a:b'm'if t else b'g',b:b'v'if t else b'',c:b''}for t in [pre,post]]
    A={a:b'm',b:b'v',c:b'v'}
    C=modules(D,A,T,{a:[1,2],b:[3,4],c:[5,6]})
    for times in product(range(3),repeat=6):
        if any(times[j]>=times[j+1]for j in [0,2,4]):continue
        for k in range(-1,3):
            i,j,l=[sum(v<=k for v in times[h:h+2])for h in (0,2,4)]
            X={p:[D[0],A,D[1]][r][p]for p,r in zip((a,b,c),(i,j,l))}
            assert (not test(X,T))==all(any((times[abs(x)-1]<=k)==(x>0)for x in row)for row in C)
            n+=1
print("checked",n)
