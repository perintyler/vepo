"""Verify all changed paths and private relay endpoints."""
from itertools import product
from pathlib import Path
import os
import tempfile


from relay_form_control import layout, routed, routes, clean
from attached_trace_control import examples


def run(where,build=True):
    old=fresh=proxy=0
    for h,s,a in product(examples(),range(6),range(2)):
        k,p=routed(3,s,a)
        assert clean(p,h)
        r=routes(p,h)
        original=layout(3,s,a)
        for x,v in routes(original,h).items():
            if x not in original:
                continue
            expected={(c,n+(c<3)) for c,n in v}
            expected.update((k+c,n+1) for c,n in v if k+c in p)
            assert expected==r[x]
            old+=sum(c<3 for c,_ in r[x])
            fresh+=sum(3<=c<k for c,_ in r[x])
            proxy+=sum(c>=k for c,_ in r[x])
    assert old and fresh and proxy
    print(old,"old,",fresh,"fresh,",proxy,"relay path lengths")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="relay-2-") as folder:
        run(Path(folder))
