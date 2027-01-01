from triggers import *
def heavy(H,x):
    k=sum(m.bit_count()*v for m,v in ((k&x,v) for k,v in H))
    if len(H)<2:return k
    (a,u),(b,v)=H
    return k+min(u*(x&b&~a).bit_count(),v*(x&a&~b).bit_count())
def separate(h,T,w):
    H=[(m,v) for m,v in h.old.items() if v>T//4]
    assert len(H)<=2
    rest=Counter(h.old)
    for m,v in H:del rest[m]
    return H,Costs(rest,h.new,w)
def test():
    raw=loadraw()
    for tag,g,f,r,h,T in hard():
        w=Work()
        upper=raw[tag]['best'][1]
        proof=Proof(None)
        best=10**10
        slack=[]
        H,A=separate(h,T,w)
        R=Costs(h.new,h.old,w)
        try:
            for x,j,y in boundaries(g,h,T,w):
                right,_=proof.segment(R,0,y)
                left,_=proof.segment(A,0,x)
                t=left+right+heavy(H,x)
                best=min(best,t)
                slack.append(upper-t)
            print(tag,upper,best,sum(k>=0 for k in slack),sorted(slack,reverse=True)[:8],dict(w))
        except OverflowError as e:print(tag,"cap",e,dict(w))
if __name__=='__main__':test()
