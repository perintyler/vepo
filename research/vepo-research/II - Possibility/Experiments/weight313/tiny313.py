from weight313 import *
w=Work()
P={1:0,2:0,3:0,4:1}
B={0:[(-1,b'a'),(0,b'bb'),(2,b'ccc'),(-3,b'dddd')],1:[(4,b'eeeee')]}
n=0
for C in [[(-1,4),(-4,2)], [(-1,-3,4),(-4,2)], [(-4,1),(-1,4)],[]]:
    for d in [1,2,3]:
        D,r=domain(P,C,{0:d,1:1},2,w)
        if not D:continue
        lb,G=necessary(P,B,C,{0:d,1:1},D,w)
        for t in product(range(4),repeat=4):
            if len(set(t[:3]))!=d:continue
            if any(min(t[v-1]for v in c if v>0)>max(t[-v-1]for v in c if v<0)for c in C):continue
            Q=[[i for i in P if t[i-1]==j]for j in range(4)]
            lim,A=assigned(P,Q)
            times={e:t[i-1]for i in P for e in [(P[i],A[i][0])]}
            for e,row in G.items():
                assert all(times[e]>=times[z]for z in row)
                actual=sum(len(b)for g,b in B[e[0]]if not g or (t[abs(g)-1]<=times[e])==(g>0))
                assert actual>=lb[e]
            n+=1
print(n,w)
