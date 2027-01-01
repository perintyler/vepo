"""Compare forced sets with the common supply of every incoming prefix."""
from historycoldguard_forced_control import forced,samples,extras,guard,graph


def common(paths):
    seen={}
    for labels,events in paths:
        keys=set()
        for i,s in enumerate(labels):
            seen[s]=seen.get(s,keys)&keys
            if i<len(events) and events[i][0] is not None:
                keys.add(events[i][0])
    return {(s,k) for s in seen for k in seen[s]}


def cold(paths):
    return not any(s in graph(paths)[0] for s,_ in forced(paths))


def run(where,build=False):
    count=0
    for paths in samples():
        if cold(paths):
            assert forced(paths)<=common(paths)
            count+=1
    print(count,"cold prefix checks")
