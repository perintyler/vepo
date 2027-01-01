from face338 import *
def peel(V,C,w):
    rounds=[]
    while V:
        active=set()
        for row in C:
            w.charge("inspect",len(row))
            T=[i for i in row if abs(i)in V]
            if len(T)>=2:active.update(T)
        U={i for i in V if i in active and -i in active}
        rounds.append(len(U))
        if V==U:break
        V=U
    return V,rounds
if __name__=='__main__':
    _,_,_,V,C,L=data()
    w=Work()
    U,r=peel(V,C,w)
    print(len(V),r,files(U,L),w)
    print('histogram',Counter(sum(abs(i)in U for i in row)for row in C))
