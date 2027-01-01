from delay424 import *
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    opt,out=outside(curves,Lim())
    q=saved(ts)
    for k in (5,6,7,8):
        i=group(ts,k)
        t,old=ts[i]
        L=Lim()
        masks0=reverse_slice(t,old,opt,out[i],100,270,L)
        ok=sum(1 for _ in masks0)
        print("length",k,ok,dict(L))
        for j,b in q[:-100]:
            if j!=i:continue
            top=max([x.bit_count()+s.bit_length()-1 for x,(s,z) in masks0.items() if x&b]+[0])
            print(t.keys[b.bit_length()-1],top,end=";")
        print()
