from grow332 import *
X,D,P,V,C,L=data()
for rep,(U,R,K)in enumerate([(V,C,L),(X,D,P)]):
    for rev in (False,True):
        for k in [8,9,10,12,16]:
            w=Work()
            try:path,rest=policy(U,sides(R,rev),K,k,w)
            except OverflowError as e:
                print("limit",rep,rev,k,e,w,flush=True);break
            print(rep,rev,k,len(path),len(rest),sorted(rest)[:12],files(rest,K),w,flush=True)
            if not rest:break
