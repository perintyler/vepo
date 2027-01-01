"""Verify each exact two-element target class in both interfaces."""
from historybranchlocal_pair_control import checks,joint,model,panel


def verify(n,order,gs):
    cache={}
    def replies(w):
        if tuple(w) not in cache:
            cache[tuple(w)]=[joint(h,[order[x] for x in w]) for h in gs]
        return cache[tuple(w)]
    count=0
    for s,t in checks(n):
        for kind in [0,1]:
            match=set(range(len(gs)))
            for w in panel(n,s,t):
                row=replies(w)
                if kind:
                    row=[r[1] for r in row]
                match={z for z in match if row[z]==row[s]}
            assert match=={s,t}
            count+=1
    return count


def run(where,build=False):
    count=sum(verify(n,list(range(n+4)),[model(n,t) for t in range(2**n)]) for n in range(6))
    print(count,"two-element target classes")
