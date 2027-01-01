"""Check all short query subsets against alias faithfulness."""
from historycorpusnumber_first_control import number,faithful,product


def separate(ts,obs,qs):
    return all(obs[x]==obs[y] or any(obs[x][q]!=obs[y][q] for q in qs)
               for x,b in ts if b for y,_ in ts)


def run(where,build=False):
    tables=list(product(range(2),repeat=2))
    count=0
    for f,flags in product(product(tables,repeat=3),product([False,True],repeat=3)):
        ts=list(enumerate(flags))
        for qs in [[],[0],[1],[0,1],[1,1,0]]:
            signatures=[tuple(row[i] for i in qs) for row in f]
            assert faithful(ts,f,number(ts,signatures))==separate(ts,f,qs)
            count+=1
    print(count,"query adequacy checks")
