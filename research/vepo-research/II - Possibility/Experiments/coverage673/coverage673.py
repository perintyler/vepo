from image672 import *
from dd665 import data665
from index665 import augmented
from math import log2
import gc
def inputs():
    p,j,V,B,T,D,x,r=next(a for a in samples() if a[:2]==((16,0),5))
    _,G,_,obs=target()
    C=(dict(data665())|dict(data665('more')))[p]
    A=augmented(B,C)
    assert valid(x,A) and len(C)==201 and all(tuple(row)==obs[i] for i,row in D.items())
    return V,dict(G=G,H=G|A,F=B|T,A=A,B=B),dict(physical={},callers=D,maps=obs)
def summarize(k,res):
    for pair in ['HG','HA','GA','FA','AB','GB','HB']:
        l,r=pair
        if l in res and r in res:
            print("log2",k,pair,round(log2(res[l])-log2(res[r]),6))
            if pair!='GA':assert res[l]<=res[r]
    if 'F' in res and 'A' in res:
        if k=='callers':assert res['F']==res['A']
        elif 'H' in res:
            gap=res['A']-res['F']
            assert res['H']<=gap
            print("changed",k,gap,"coverage",round(log2(res['H'])-log2(gap),6))

if __name__=='__main__':
    V,form,types=inputs()
    for k,d in types.items():
        res={}
        for name,g in form.items():
            gc.collect()
            try:r=count(k+name,V,g,d,"collapse")
            except OverflowError as e:print('limit',k,name,repr(e));continue
            if r:res[name]=r[0]
            del r
        summarize(k,res)
