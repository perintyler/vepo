from both531 import *
from math import log2
def branch(O,F,path,w):
    res=reduce(F,path,w)
    if res is None:return 0
    fixed,R=res
    if path in TREE:
        j=TREE[path]
    else:
        V=O-fixed
        order,width=min_fill(graph(V,R),w)
        try:
            z=compile_index(V,R,order,w)[0]
            print('count',path,len(V),max(width),z.bit_length())
            return z
        except OverflowError as e:
            if str(e)!='live':raise
            j=next(i for i in [2020,2152,1654,1649] if i in V)
            print('split',path,j)
    return sum(branch(O,F,path+(i,),w) for i in [j,-j])
def main():
    check()
    TREE[(900,-1326,-1787,1884)]=2152
    for region in [lower,upper]:
        if region==upper:
            TREE[-900,2109]=2152
            TREE[-900,2109,-2152]=1654
        O,F=region()
        total=0
        for i in [-900,900]:
            w=Work()
            try:total+=branch(O,F,(i,),w)
            finally:print(dict(w))
        print(region.__name__,total,log2(total))
if __name__=='__main__':main()
