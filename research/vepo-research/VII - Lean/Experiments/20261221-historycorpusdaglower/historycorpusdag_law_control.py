"""Compare faithful numbering with coverage on all short subsets."""
from historycorpusdag_edges_control import graph
from historycorpusdag_codes_control import profiles
from historyfrontiertags_tags_control import subsets
from historycorpusnumber_first_control import number,faithful


def run(where,build=False):
    count=0
    for n in range(11):
        sites=range(1,n+1)
        graphs=list(map(graph,range(n+1)))
        rows=profiles(graphs,sites,0,[{i} for i in sites])
        ts=[(x,False) for x in reversed(range(n+1))]+[(0,True)]
        for qs in subsets(range(n)):
            labels=number(ts,[tuple(row[q] for q in qs) for row in rows])
            assert faithful(ts,rows,labels)==(len(qs)==n)
            count+=1
    print(count,"subset comparisons")
