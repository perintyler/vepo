from tail420 import *
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    opt,out=outside(curves,Lim())
    q=saved(ts)
    e=[v-w for v,w in zip(sequence(q,ts),opt)]
    print("tops",sorted(enumerate(e),key=lambda z:-z[1])[:16])
    print("regrets",e[-80:])
    for h in [270,280,284,290,300]:
        for d in [52,65]:
            s=backwards(ts,opt,q,d,h,128,[5,6,7])
            if s:
                print("order",json.dumps([ts[i][0].keys[b.bit_length()-1].decode() for i,b in s]))
                exit()
