from sides import *
from order_search import seed,hull,descend
def profiles():
    for tag,g,f,r,h,T in hard():
        w=Work()
        B=list(boundaries(g,h,T,w))
        proof=Proof(None)
        for rev in (False,True):
            a=Costs(h.new,h.old,w) if rev else Costs(h.old,h.new,w)
            masks=sorted({row[2 if rev else 0] for row in B})
            lo,hi=g.U,0
            for x in masks:lo&=x;hi|=x
            p=g.succ if rev else g.pred
            q=g.pred if rev else g.succ
            print(tag,rev,len(masks),lo.bit_count(),hi.bit_count(),[(v,(m&hi).bit_count(),(m&hi&~lo).bit_count()) for m,v in a.old.most_common(4)])
            for x in [lo,hi]:
                c=a.restrict(0,x)
                start,end=c.old.pop(x,0),c.new.pop(x,0)
                print('mask',x.bit_count(),'endpoints',start,end,'top',[(m.bit_count(),v) for m,v in c.old.most_common(4)],[(m.bit_count(),v) for m,v in c.new.most_common(4)])
                ord=seed(c,x)
                blocks=hull(c,ord)
                print('shape',[v.bit_count() for v in blocks], 'minimal',sum(not p[j]&x for j in bits(x)),'maximal',sum(not q[j]&x for j in bits(x)))
                try:print('solved',proof.segment(a,0,x)[0])
                except OverflowError as err:print(err)
            try:print('core',proof.separate(a,lo,hi).bit_count())
            except (ValueError,OverflowError) as err:print('core fails',err)
if __name__=='__main__':profiles()
