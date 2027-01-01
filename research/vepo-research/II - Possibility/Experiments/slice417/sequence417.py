from merge415 import *

def saved(ts):
    w=Path(__file__).parent.parent/"beam416/main.log"
    names=json.loads(w.read_text().splitlines()[-1].split(" ",1)[1])
    loc={s.decode():(i,x) for i,(t,old) in enumerate(ts) for s,x in t.index.items() if x&t.opt}
    assert len(names)==len(set(names))==len(loc)
    return [loc[s] for s in names]

def sequence(order,ts):
    active=[old for t,old in ts]
    costs=[sum(t.choose(old)[0] for t,old in ts)]
    for i,b in order:
        t=ts[i][0]
        x=active[i]
        active[i]^=b
        costs.append(costs[-1]+t.choose(active[i])[0]-t.choose(x)[0])
    return costs
