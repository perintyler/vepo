from real421 import *
def inspect(ts,curves,order,ls):
    ids=[group(ts,k) for k in ls]
    base=outside_only(curves,ids)[::-1]
    outside=[base[0]]
    states=[old^t.opt for t,old in ts]
    for i,b in reversed(order[-100:]):
        if i in ids:continue
        x=states[i]
        t=ts[i][0]
        states[i]^=b
        outside.append(outside[-1]+t.choose(x^b)[0]-t.choose(x)[0])
    print(ls,"excess",[v-w for v,w in zip(outside,base)])
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    opt,out=outside(curves,Lim())
    order=saved(ts)
    for g in [(5,7),(5,6,7),(4,5,6,7),(4,5,6,7,8),(4,5,6,7,8,11)]:
        inspect(ts,curves,order,g)
    for k in [4,8,9,10,11,13,14]:
        try:
            z=real(ts,opt,out,(5,7,k),270,100,order)
        except OverflowError:
            print("guard",k)
            continue
        if z and score(ts,opt,z)[0]==270:
            print("order",json.dumps([ts[i][0].keys[b.bit_length()-1].decode() for i,b in z]))
            break
