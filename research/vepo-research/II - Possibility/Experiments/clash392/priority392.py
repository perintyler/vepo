from tracefix392 import *
def checked(R,s,w):return None if any(-x in s for x in s)else units(R,s,w)
def candidates(R,path,G,side,hard,g,w):
    fixed={-x for x in G}
    X=checked(R,{-x for x in path}|(fixed if side else (fixed|hard)-{-x for x in hard}|{g}),w)
    Y=checked(R,set(path)|(fixed if not side else (fixed|hard)-{-x for x in hard}|{g}),w)
    return X,Y
def scan(R,path,pool,side,hard,g,w):
    X=checked(R,{-x for x in path}|{-x for x in pool if side or x not in hard}|(set()if side else {g}),w)
    Y=checked(R,set(path)|{-x for x in pool if not side or x not in hard}|({g}if side else set()),w)
    if not X or not Y:return
    forms=[]
    for m in range(1,(1<<len(path))-1):
        S={x if m>>j&1 else -x for j,x in enumerate(path)}
        U=checked(R,S|{g},w)
        if U is not None and not U-X-Y:forms.append(U)
    return X,Y,forms
if __name__=='__main__':
    V,C,rep,R,L=data();B=targets();w=Work()
    for j,hard,side in [(1,{1604,1606,1607},1),(2,{1418,1419,1420,1422},0)]:
        (path,p),=pools(R,B[j],w)
        for g in sorted(hard):
            t=scan(R,path,p,side,hard,g,w)
            if not t:print(g,'impossible');continue
            X,Y,forms=t
            print(g,len(X),len(Y),len(forms))
            for U in forms:
                D=attempt(R,X,U,Y,w)
                print("ok"if isinstance(D,list)else D)
    print(w)
