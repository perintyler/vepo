from collections import Counter
from git_line_order import load
from line_wire import offsets
from measure_wire import align
from invariant_copy import pack, unpack
from stride import hull, supports


def options(a,b):
    indices=offsets(a)
    last=0
    menus=[]
    for i,w,t in align(a,b):
        old=a[indices[i]:indices[i+w]]
        menus.append([a[last:indices[i]]])
        menus.append([t,old] if old!=t and abs(len(t)-len(old))<=8 else [t])
        last=indices[i+w]
    menus.append([a[last:]])
    assert b''.join(m[0] for m in menus)==b
    return menus


def recover(menus,b,where):
    mins=[min(map(len,m)) for m in menus]
    opts=[{len(w)-n for w in m} for n,m in zip(mins,menus)]
    D=max(map(max,opts))
    L=supports(opts,D)
    R=supports(opts[::-1],D)[::-1]
    B=len(b)-sum(mins)
    count=Counter({0:1})
    for m,n in zip(menus,mins):
        nxt=Counter()
        for w in m:
            for x,c in count.items():
                nxt[x+len(w)-n]+=c
        count=nxt
    shift=0
    for i,menu in enumerate(menus):
        for w in menu:
            for j,c in enumerate(w):
                t=where-shift-j
                u=B-t-len(w)+mins[i]
                if c==b[where] or t not in L[i] or u not in R[i+1]:
                    continue
                chosen=[None]*len(menus)
                chosen[i]=w
                for a in reversed(range(i)):
                    y=next(x for x in menus[a] if t-len(x)+mins[a] in L[a])
                    chosen[a]=y
                    t-=len(y)-mins[a]
                for a in range(i+1,len(menus)):
                    y=next(x for x in menus[a] if u-len(x)+mins[a] in R[a+1])
                    chosen[a]=y
                    u-=len(y)-mins[a]
                result=b''.join(chosen)
                assert t==u==0 and len(result)==len(b) and result[where]!=b[where]
                return result,count[B]
        shift+=mins[i]
    raise AssertionError('stale projection')


def run():
    ids,_,regular,opaque,source=load()
    print(ids[-1],source)
    cost=Counter()
    work=Counter()
    for path,versions in sorted(regular.items()):
        for (_,a),(_,b),(_,c) in zip(versions,versions[1:],versions[2:]):
            width=len(a)+len(b)+len(c)
            if cost['cases']>=40 or width>120000 or cost['aligned']+width>2000000:
                continue
            cost['aligned']+=width
            menus=options(a,b)
            if sum(max(map(len,m))-min(map(len,m)) for m in menus)>1000:
                continue
            variable=[i for i,m in enumerate(menus) if len(m)>1]
            if not variable:
                continue
            t=b''.join(x for _,_,x in align(b,c))
            if not t or cost['index']+len(t)+len(b)>600000:
                continue
            masks=hull(menus,len(b),work)
            assert all(mask>>v&1 for mask,v in zip(masks,b,strict=True))
            unstable=[i for i,mask in enumerate(masks) if mask.bit_count()>1]
            if not unstable:
                continue
            changed,count=recover(menus,b,unstable[0])
            assert count>=2
            lo=sum(len(m[0]) for m in menus[:variable[0]])
            hi=sum(len(m[0]) for m in menus[:variable[-1]+1])
            assert lo<=unstable[0]<=unstable[-1]<hi
            def forbidden(xs):
                y=bytearray(b)
                for i in xs:
                    y[i]^=1
                return bytes(y)
            truth=pack([b],t)
            guarded=pack([b,forbidden(unstable)],t)
            coarse=pack([b,forbidden(range(lo,hi))],t)
            assert len(truth)<=len(guarded)<=len(coarse)
            for f in (guarded,coarse):
                assert unpack(changed,f,len(t))==unpack(b,f,len(t))==t
            assert unpack(b,truth,len(t))==t
            cost.update(dict(cases=1,index=len(t)+len(b),literals=len(t),fixed=len(truth),
                             guarded=len(guarded),coarse=len(coarse),unstable=len(unstable),
                             conservative=hi-lo,improved=len(guarded)<len(coarse),
                             fixed_stale=unpack(changed,truth,len(t))!=t,options=len(variable)))
            cost['max_count']=max(cost['max_count'],count)
            print(len(b),len(t),len(variable),count,len(unstable),hi-lo,len(truth),len(guarded),len(coarse))
    print(dict(cost),dict(work))


if __name__=='__main__':
    run()
