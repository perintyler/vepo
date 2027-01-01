from quartet423 import *

def margins_early(ts,out,opt,order,depth):
    L=Lim()
    data=[]
    for i,x in order[:-100]:
        t,old=ts[i]
        if t.k not in (5,6,7,8):continue
        v=conv(option(t,old,(x,0),L),out[i],L)
        slack=[u-w for u,w in zip(v,opt)][:len(opt)-depth]
        h=max(slack)
        print(t.keys[x.bit_length()-1],h,slack.index(h))
        data.append((i,x,h))
    print("work",dict(L))
    return data
def swap(ts,opt,out,order,key):
    q=order.copy()
    q.remove(key)
    q.append(key)
    vals=sequence(q,ts)
    print("prefix",max(v-w for v,w in zip(vals[:-100],opt)),max(v-w for v,w in zip(vals[:-65],opt)))
    for d in [74,100]:
        z=real(ts,opt,out,(5,6,7,8),270,d,q)
        if z:
            print("order",json.dumps([ts[i][0].keys[b.bit_length()-1].decode() for i,b in z]))
            break
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    opt,out=outside(curves,Lim())
    q=saved(ts)
    data=margins_early(ts,out,opt,q,45)
    key=next((i,x) for i,x,h in data if ts[i][0].keys[x.bit_length()-1]==b"landed")
    swap(ts,opt,out,q,key)
