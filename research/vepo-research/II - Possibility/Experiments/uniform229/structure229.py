from universal228 import *
for t,n,g,R,C in fixtures():
    T=[r[:4]for r in R]
    w=Work()
    _,A=linear(g,T,[1<<i for i in range(n)],w)
    L,U=interval(g,A,Flow())
    B=U&~L
    print(t,n,B.bit_count(),sum(sizes[t]))
    for y in bits(B):
        print(y.bit_length()-1,sizes[t][y.bit_length()-1],[i.bit_length()-1 for i in bits(g.pred[y]&B)],
              [(c,(a&~b).bit_count(),(b&~a).bit_count(),(a&b).bit_count())for a,b,c,z in T if z==y and a!=b and c])
    for sign in [1,-1]:
        cnt=[]
        for i,r in enumerate(A):
            v=[sign*x-s for x,s in zip(r,sizes[t])]
            if not B:continue
            M,H,J,_,_=fix(g,sizes[t],[v],L,U)
            if sign<0:
                M=Groups(M.paths,[(-b,-a)for a,b in M.rules])
            c,p=cut(M,H,J,0,Flow())
            cnt.append((p[0].bit_count(),i))
        if cnt:print('uniform extremum',sign,max(cnt))
