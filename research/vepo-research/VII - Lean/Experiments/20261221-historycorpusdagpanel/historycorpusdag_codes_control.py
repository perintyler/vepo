"""Independent and pooled groups separate different pairs."""
from historycorpusdag_edges_control import graph
from historyfrontier_verify_control import raw
from historyfrontiertags_tags_control import code,answers


def profiles(graphs,sites,base,groups):
    status=[None]*len(groups)
    keys=[]
    rows=[]
    for g in graphs:
        passed={i for i in sites if raw(g,[i,base],[])}
        k=code(groups,status,passed)
        row=answers(groups,status,passed)
        assert answers(groups,*k)==row
        rows.append(row)
        keys.append(k)
    assert len(set(keys))==len(set(rows))
    return rows


def run(where,build=False):
    for n in range(20):
        graphs=list(map(graph,range(n+1)))
        sites=range(1,n+1)
        single=profiles(graphs,sites,0,[{i} for i in sites])
        joint=profiles(graphs,sites,0,[set(sites)])
        assert len(set(single))==n+1
        assert len(set(joint))==min(2,n+1)
        assert all(row!=joint[0] for row in joint[1:])
    print("20 families with and without pooling")
