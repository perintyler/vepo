from split392 import *
V,C,rep,R,L=data();B=targets();w=Work()
(path,p),=pools(R,B[1],w)
assert 1599 in p and Counter(rep.values())[1599]==1 and not any(1599 in h for h in B)
X=checked(R,{-x for x in path},w);Y=checked(R,set(path),w)
found=0
for m in range(1,(1<<len(path))-1):
    S={x if m>>j&1 else -x for j,x in enumerate(path)}
    U=checked(R,S|{1599},w)
    if U and not U-X-Y-{1599} and isinstance(attempt(R,X,U,Y,w),list):
        found+=1;print('fallback',m)
assert found
for g in (1604,1606,1607):
    A,Z,forms=scan(R,path,p,1,{1604,1606,1607},g,w)
    for i,k in product([206,-206],repeat=2):
        xx=checked(R,A|{i},w);yy=checked(R,Z|{k},w)
        if not xx or not yy:print('excluded',g,i,k);continue
        for F in forms:
            G=checked(R,F|(xx&yy),w)
            if G and not G-xx-yy and isinstance(attempt(R,xx,G,yy,w),list):
                print("rule",g,i,k,sorted(set(path)&G));break
        else:raise AssertionError
assert checked([(-1,2)],{1,-1},w)is None and units([(-1,2)],{1,-1},w) is not None
print(w)
