"""Run the fixed raw tests in order, returning on the first mismatch."""
from historybranchrawtest_scan_control import plans,model,view


def decide(ws,h,t,j=1):
    for k,w in enumerate(ws,1):
        if view(h,w)[j]!=view(t,w)[j]:
            return False,k
    return True,len(ws)


def run(where,build=False):
    count=wrong=0
    for n,s,ws in plans(where,6):
        rows=[model(n,t) for t in range(2**n)]
        bound=int(s!=0)+int(s!=2**n-1)
        assert len(ws)==bound
        for t,h in enumerate(rows):
            ok,k=decide(ws,rows[s],h)
            assert ok==(t==s) and k<=bound and (not ok or k==bound)
            wrong+=decide(ws,rows[s],h,2)[0]!=(t==s)
            count+=1
    assert wrong
    print(count,"raw decisions,",wrong,"errors on substituting reduced answers")
