"""Expand only small certificates, turn their status bits into actual requests."""
import json
import sys
from check_pack import check


def expand(cert,i):
    t,k,g,h,*refs=cert[i]
    if not refs:
        return [[x] for x in range(g)]
    if len(refs)==1:
        rows=expand(cert,refs[0])
        return [a[:k+(j<h)] for j,a in enumerate(rows[:g])]
    l,r=refs
    yes=expand(cert,l)
    no=expand(cert,r)
    used=set(sum(yes,[]))
    high=1<<(t-1)
    spare=iter(j for j in range(high) if j not in used)
    for group in no:
        z=[v+high for v in group]
        if len(z)<k:
            z.append(next(spare))
        yes.append(z)
    return yes


def simulate(cert,i):
    t,k,g,h=cert[i][:4]
    assert h==0 and k>=2
    groups=expand(cert,i)
    assert list(map(len,groups))==[k]*g
    labels={(a,b):z for a,row in enumerate(groups) for b,z in enumerate(row)}
    assert len(set(labels.values()))==len(labels)==g*k
    paths=set(labels)
    losses={w:{(w[0],j) for j in range(k) if j!=w[1]} for w in labels}
    losses[None]=set()
    safe={}
    for w,z in labels.items():
        for j in range(t,0,-1):
            if not z & (1<<(j-1)):
                safe.setdefault((j,z>>j),paths.copy()).difference_update(losses[w])
    inverse={v:w for w,v in labels.items()}
    for w,dead in losses.items():
        prefix=0
        paid=set()
        for j in range(t,0,-1):
            request=safe.get((j,prefix),paths)
            erased=bool(request & dead)
            if not erased:
                paid.update(request)
            prefix=prefix*2+erased
        assert prefix==labels.get(w,0)
        if prefix:
            identified=inverse[prefix]
            final=paths-losses[identified]
        elif 0 not in inverse:
            identified=None
            final=paths
        else:
            final=losses[inverse[0]]
            identified=inverse[0] if final & dead else None
        if not final & dead:
            paid.update(final)
        assert identified==w and paid==paths-dead
    return len(losses)


if __name__=="__main__":
    if not __debug__:
        sys.exit("enable assertions")
    nodes=json.load(sys.stdin)
    check(nodes)
    jobs=[j for j,(t,k,g,h,*_) in enumerate(nodes) if t<=8 and 2<=k<=6 and h==0 and g]
    print(len(jobs),"schedules,",sum(simulate(nodes,i) for i in jobs),"mask and absence cases")
