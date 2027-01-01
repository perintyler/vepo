from tiny711 import *
if __name__=='__main__':
    shared()
    ks=groups()
    w=Work()
    for p,j,V,B,T,D,x,r in samples():
        merge(w,check((x,B,B|T,D,ks[p])))
    print('history',dict(w))
