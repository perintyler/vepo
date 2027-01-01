from vary422 import *
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    opt,out=outside(curves,Lim())
    order=saved(ts)
    for ls in [(5,6,7,8),(4,5,6,7,8)]:
        for h in [270,279,290,300]:
            z=real(ts,opt,out,ls,h,65,order)
            if z:
                print("order",json.dumps([ts[i][0].keys[b.bit_length()-1].decode() for i,b in z]))
                if h==270:exit()
                break
