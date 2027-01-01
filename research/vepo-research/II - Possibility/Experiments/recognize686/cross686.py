from common686 import *
from sample666 import model
def cross():
    a,S,out=active()
    qs=[z[0][1] for _,z in sorted(out.items())]
    common=set().union(*qs)
    u,edits=canonical(a)
    w=Work()
    for i,q in enumerate(qs):
        for j in range(3):
            if i!=j:
                print(i,j)
                implies(a,q,q|qs[j],Work())
        for r in [(-988,),(-1656,),(-976,)]:
            y=model(set(a.x),sorted(q),r,[{k for k in u if u[k]}],w)
            if y is None:continue
            image=labels(y,a.obs)
            signs=signed(a.obs,image)
            targets=[bool(model(set(y),sorted(s|signs),(),[],w)) for s in qs+[common]]
            assert targets[i]
            print("witness",i,r,targets,len(image^a.input))
    print("work",dict(w))
if __name__=='__main__':cross()
