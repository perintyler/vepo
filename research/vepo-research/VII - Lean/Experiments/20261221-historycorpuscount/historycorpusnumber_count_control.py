"""Test exact diversity on arbitrary successful subsets including empty."""
from historycorpusnumber_first_control import number,faithful,product


def run(where,build=False):
    count=0
    for modes,f in product(product(range(3),repeat=4),repeat_maps()):
        ts=[(i,m==2) for i,m in enumerate(modes) if m]
        r=number(ts,f)
        active={f[i] for i,b in ts if b}
        keys={f[i] for i,_ in ts}
        assert len({r[i] for i,_ in ts})==len(active)+int(bool(keys-active))
        count+=1
    print(count,"minimum counts over support and demand subsets")


def repeat_maps():
    return product(range(4),repeat=4)
