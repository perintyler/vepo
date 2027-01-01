"""An extra singleton may introduce a conflict and cannot repair one."""
from historycoldrepair_combine_control import feasible,paths,choices


def run(where,build=False):
    count=strict=0
    for s in range(4):
        for p in [1,2,3,4]:
            for xs in choices(set(range(4))-{s},3):
                ok=feasible(paths(s,xs,p),1)
                for x in range(4):
                    new=feasible(paths(s,xs|{x},p),1)
                    assert ok or not new
                    strict+=ok and not new
                    count+=1
    assert strict
    print(count,"inclusions and",strict,"strict losses")
