from split147 import *
from eventdp import event
def measure():
    raw=loadraw()
    for tag,g,f,r,h,T in hard():
        w=Work()
        cap=raw[tag]['best'][1]
        proof=Proof(None)
        H,A=separate(h,T,w)
        B=[row for row in h.new.most_common() if row[1]>T//10]
        left=Costs(A.old,A.new.copy(),w)
        for m,v in B:del left.new[m]
        R=Costs(h.new,h.old,w)
        lo,hi=[],[]
        times=Counter()
        try:
            for x,j,y in boundaries(g,h,T,w):
                b=[(m,v) for m,v in B if not m&~x]
                a=[(m&x,v) for m,v in H if m&x]
                rv,_=proof.segment(R,0,y)
                av,_=proof.segment(A,0,x)
                rem,_=proof.segment(left,0,x)
                ev,_=event(x,a,b,w)
                lo.append(rv+av+heavy(H,x))
                hi.append(rv+rem+ev)
                times[len(a),len(b)]+=1
            print(tag,cap,min(lo),min(hi),sum(v<cap for v in lo),sum(v<cap for v in hi),times,dict(w))
        except OverflowError as e:print(tag,'cap',e,dict(w))
if __name__=='__main__':measure()
