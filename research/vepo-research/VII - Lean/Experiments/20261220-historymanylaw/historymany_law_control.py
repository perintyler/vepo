"""Compare full branching and unary observations on each rejecting pair."""
from historymany_schedule_control import allcases
from historymany_controls import execute
from historymutual_raw_control import words


def run(where,build=False):
    n=no=0
    src=""
    expected=[]
    for d in range(3):
        for w in [[0,1],[0,0,1]]:
            high=set()
            low=set()
            for m,u,_,a,b in allcases(d,w):
                if a!=b:
                    high.add(tuple(u))
                    if m<=1:
                        low.add(tuple(u))
            assert low==high
            for u in words:
                src+=f"#eval HistoryMutual.candidate {d} {u} {w}\n"
                expected.append(tuple(u) in high)
                no+=int(tuple(u) not in high)
                n+=1
    assert [x=="true" for x in execute(where,src)]==expected
    print(n,"comparisons,",no,"failed supply, unrestricted and unary agree")
