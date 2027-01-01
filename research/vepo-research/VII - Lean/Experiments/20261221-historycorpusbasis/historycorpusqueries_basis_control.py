"""Exhaustively challenge the k−1 bound via greedy refinement."""
from historycorpusqueries_criterion_control import separate,product


def grow(ts,obs):
    qs=[]
    while not separate(ts,obs,qs):
        before=len({tuple(obs[x][i] for i in qs) for x,b in ts})
        i=next(i for x,b in ts if b for y,_ in ts if obs[x]!=obs[y]
               if all(obs[x][q]==obs[y][q] for q in qs)
               for i in range(len(obs[x])) if obs[x][i]!=obs[y][i])
        qs.append(i)
        assert before<len({tuple(obs[x][j] for j in qs) for x,b in ts})
    return qs


def run(where,build=False):
    count=0
    assert grow([],[])==[]
    for obs in product(list(product(range(2),repeat=3)),repeat=4):
        for flags in [(1,0,0,0),(1,0,1,0),(1,1,1,1)]:
            assert len(grow(list(enumerate(flags)),obs))<=len(set(obs))-1
            count+=1
    print(count,"bounded selections plus empty support")
