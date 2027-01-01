from credit749 import *
from series739 import Series

class Uncut(Series):
    peel=Peel.peel
    prepare=Peel.prepare

def build(args,w,mode,yes=set(),no=set()):
    ix=Nearest(*args)
    if not ix.count:return 0,0
    physical,rows,flags,payments,top=encode(*args[:4],ix.obs,w)
    fixed,tail=simplify_units(physical,w)
    outside=payments-set(map(abs,fixed))
    if mode!='A':
        active=reachable(frozenset(map(frozenset,tail)),w)
        minimum=optimizer(payments,w)
        total=len(payments&fixed)
        for part in components(active,w):
            local={abs(t) for c in part for t in c}&payments
            assert local<=outside
            outside-=local
            b=minimum(part)
            total+=b
            top,flag=mark(local,b+1,top,rows,w)
            if flag:outside.add(flag)
        assert total==ix.distance
        cap=1
    else:cap=ix.distance+1-len(fixed&payments)
    w['slack']=len(outside)

    simple,visible,fixed,expand=reduce_formula(rows,flags,w)
    seq=graded_order(simple,visible,expand,w)
    excess=mode in 'CD'
    if not excess:outside=payments
    obj=SimpleNamespace(bad=False,base=len(outside&fixed),rows=simple,visible=visible,
        cost=Counter(expand[i] for i in outside if i in expand),
        channels={i-TRUE-1:t for i,t in expand.items() if i>TRUE},
        on={i-TRUE-1 for i in fixed if i>TRUE})
    return ix,obj,seq,expand

def borrow(dst,src):
    _,a,seq,exp=dst
    _,_,other,back=src
    pos={v:j for j,v in enumerate(other)}
    rank={}
    for i in exp.keys()&back.keys():
        v=abs(exp[i])
        rank[v]=min(rank.get(v,len(pos)),pos[abs(back[i])])
    queue={side:iter(sorted([i for i in seq if i in rank and (i in a.visible)==side],key=rank.get)) for side in (True,False)}
    out=[next(queue[i in a.visible]) if i in rank else i for i in seq]
    assert sorted(out)==sorted(seq)
    assert [i in a.visible for i in out]==sorted(i in a.visible for i in seq)
    print("order",len(seq),len(rank),sum(i!=j for i,j in zip(seq,out)))
    return out

def query(key,task,dst,seq,full=False,yes=set(),no=set()):
    ix,a,_,_=dst
    gc.collect()
    memory()
    precision(1)
    z=(Peel if full else Uncut)(seq)
    try:
        buckets=z.prepare(a,seq,yes,no)
        n=z.w["nodes"]
        t=z.finish(buckets)
        print("ok",key,task,n,dict(z.w),t)
        if not yes and not no:
            assert (t[2:] if full else t[:2])==(ix.distance,ix.count)
            if not full and key[0]==(8,0):assert t[2]==(613063 if key[1]==0 else 647538)
        return t
    except (OverflowError,RecursionError) as e:
        print("unknown",key,task,z.phase,z.last,str(e),dict(z.w))
        return 'unknown'
def trial(key,args):
    A,B=[build(args,Budget(),v) for v in 'AB']
    seq=borrow(A,B)
    a=query(key,"AwithB",A,seq)
    b=query(key,"BwithA",B,borrow(B,A))
    if a!='unknown':
        if b!='unknown':assert a==b
        query(key,"full",A,seq,True)
if __name__=='__main__':
    for key,args in cases():
        if key in [((8,0),0),((8,0),8),((16,0),5)]:trial(key,args)
