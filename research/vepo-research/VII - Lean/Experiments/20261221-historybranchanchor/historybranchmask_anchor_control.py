"""A query agreeing on the joint pair may distinguish rivals by its raw bit."""
from historybranchmask_cover_control import candidates,combinations,joint,model,required


def table(n,order,gs):
    pairs=list(combinations(range(2**n),2))
    rows=[]
    for w in candidates(n):
        row=[joint(g,[order[x] for x in w]) for g in gs]
        joint_eq={p for p in pairs if row[p[0]]==row[p[1]]}
        raw_eq={p for p in pairs if row[p[0]][1]==row[p[1]][1]}
        assert joint_eq<=raw_eq
        rows.append((w,joint_eq,raw_eq))
    return pairs,rows


def run(where,build=False):
    count=0
    for n in range(1,5):
        pairs,rows=table(n,list(range(n+4)),[model(n,s) for s in range(2**n)])
        for p in pairs:
            a,b=p
            if not required(a,b):
                continue
            for i in range(n):
                if not (a^b)>>i&1:
                    assert all((s>>i&1)==(t>>i&1) for s,t in pairs
                               if all(p not in eq or (s,t) in raw for _,eq,raw in rows))
                    count+=1
    print(count,"shared-coordinate constraints")
