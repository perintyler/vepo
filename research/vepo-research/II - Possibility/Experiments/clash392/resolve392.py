from split392 import *
V,C,rep,R,L=data();B=targets();w=Work()
(path,p),=pools(R,B[2],w)
for g in [1418,1419,1420,1422]:
    for i,k in product([1654,-1654],repeat=2):
        X=checked(R,{-x for x in path}|{g,i},w)
        Y=checked(R,set(path)|{k,-1418},w)
        if not X or not Y:continue
        issues=Counter()
        for m in range(1,(1<<len(path))-1):
            S={x if m>>j&1 else -x for j,x in enumerate(path)}
            U=checked(R,S|{g}|({-1418}if g!=1418 else set())|(X&Y),w)
            if not U:continue
            if U-X-Y:issues['extra',tuple(sorted(U-X-Y))]+=1;continue
            D=attempt(R,X,U,Y,w)
            if isinstance(D,list):print('ok',g,i,k,m);break
            issues['clash',D[0][:3]]+=1
        else:print('fail',g,i,k,issues)
print(w)
