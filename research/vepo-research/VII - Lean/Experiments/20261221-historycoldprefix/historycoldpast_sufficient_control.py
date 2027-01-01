"""Separate the sufficient prefix test from the exact guard."""
from historycoldpast_common_control import common,cold,samples,extras,guard,graph


def safe(paths,add):
    keys=common(paths)
    return all(not any(l==s or (l==t and k!=x) for l,k in keys)
               for s,(x,_),t in graph(add)[1])


def run(where,build=False):
    count=strict=0
    for paths in samples():
        if not cold(paths):
            continue
        for add in extras():
            assert not safe(paths,add) or guard(paths,add)
            strict+=not safe(paths,add) and guard(paths,add)
            count+=1
    assert strict
    print(count,"sufficient checks and",strict,"strict examples")
