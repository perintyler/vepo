"""Force omitted symbols and check exact unary schedules."""
from historycertificate_line_control import replay


def run(where,build=False):
    ts=[[0,0,1],[0,0,0,1],[0,0,0,0,1],[0,0,0,1,1]]
    words=[[9,7,1],[6,5,9,2,1],[3,9,3,4,2]]
    cases=[(2,0,1,ts,[w]) for w in words]
    for result in replay(where,cases):
        size,w,rows,q,a,b=result
        assert size==2 and len(rows)==len(set(w))
        assert all(len(ps)==1 for _,ps in rows)
        assert a[0]==b[0] and len(a[0])<len(rows)
        assert a[1]==b[1] and a[2]!=b[2]
        print("filtered input",w,"tips",q,"survivors",a[0])
