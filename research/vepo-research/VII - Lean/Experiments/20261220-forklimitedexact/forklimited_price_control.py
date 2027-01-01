"""Exhaust the at most six distinct path obligations in each small fixture."""
from forklimited_controls import execute
from forklimited_lower_control import witnesses, candidates
from forklimited_plan_control import layouts, plan
from forklimited_upper_control import agrees


def run(where,build=False):
    src="#eval do\n"
    results=[]
    for ids,i,h,k in layouts():
        worlds=[g for _,_,_,g in witnesses(ids,i,h,k)]
        def fails(w):
            return sum(1<<j for j,g in enumerate(worlds) if not agrees(g,w,i))
        choices=set(map(fails,candidates(ids,k)))
        target=63
        reached={0}
        for size in range(7):
            if target in reached:
                break
            reached|={a|b for a in reached for b in choices}
        assert target in reached
        assert size==len(plan(ids,i,h,k))
        src+=f"  IO.println (predicted {ids} {i} {h} {k})\n"
        results.append(str(size))
    assert execute(where,src)==results
    print(len(results),"independent six-path minima",dict((i,results.count(i)) for i in sorted(set(results))))
