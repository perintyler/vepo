"""Reconstruct the two forced nearest-port patterns independently."""
from forkweight_controls import execute
from forkexit_family_control import parse,distances,observe


def packet(where,xs,i,c,method="ForkRepeat.boundedPacket"):
    t=c+len(xs)
    src=f"""#eval do
  let p := {method} {xs} {t} {i} {c}
  IO.println p.rows
  IO.println p.inputs
  IO.println (ForkWeight.minimumLength {xs} {i} {c})
"""
    rows,w,n=map(parse,execute(where,src))
    assert n==max(2*len(xs),len(xs)*(c-len(xs)+1)+sum(i<x for x in xs))
    return [(x,y) for x,ps in rows for y in ps],w,n


def nearest(ext,a,xs):
    ds=distances(ext,a)
    m=min(ds[x] for x in xs)
    return {x for x in xs if ds[x]==m}


def run(where,build=False):
    for xs,i in [([2,4,6],1),([2,4,6],3),([6,2,4],7),([3,4,5,6],2)]:
        ext,w,n=packet(where,xs,i,6)
        mx=observe(ext+[(x,i) for x in xs],w)[0]
        assert len(set(w))==2*len(xs) and len(w)>=n
        assert len(mx)==len(xs)
        for x,a,b in zip(xs,w[:len(xs)],mx,strict=True):
            assert nearest(ext,a,xs)=={x}
            assert nearest(ext,b,xs)==set(xs)-{x}
        print(xs,i,len(w),n,mx)
    ext,w,n=packet(where,[2,4,6],1,6,"ForkSlots.packet")
    assert len(w)==len(set(w))==9<n
    assert any(len(nearest(ext,a,[2,4,6]))==3 for a in w)
    print("relaxing distinct cap gives 9 positions against",n)
