from pools391 import *
raw=units
def units(R,s,w):
    return None if any(-x in s for x in s) else raw(R,s,w)
V,C,rep,R,L=data();B=targets()
w=Work()
for j,h in enumerate(B):
    if j==0:continue
    for path,G in pools(R,h,w):
        X=units(R,{-x for x in path},w)
        Y=units(R,set(path),w)
        summary=Counter();miss=[]
        for g in sorted(G):
            memo={}
            for side in [0,1]:
                A,Z=(units(R,X|{g},w),Y)if side==0 else (X,units(R,Y|{g},w))
                if A is None or Z is None:summary["impossible"]+=1;continue
                reason='empty'
                for m in range(1,(1<<len(path))-1):
                    if m not in memo:
                        S={x if m>>i&1 else -x for i,x in enumerate(path)}
                        memo[m]=units(R,S|{g},w)
                    U=memo[m]
                    if U is None:continue
                    if U-A-Z:
                        if reason=='empty':reason='extra'
                        continue
                    if isinstance(attempt(R,A,U,Z,w),list):reason='ok';break
                    reason='clash'
                summary[reason]+=1
                if reason!='ok':miss.append((g,side,reason))
        print(j,summary,miss,flush=True)
print(w)
