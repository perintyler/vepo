"""Check filtering with and without omitted classes."""
from historytips_origin_control import get
from historyschedule_order_control import valid
from historyreplay_wire_control import replay


def run(where,build=False):
    for w,count in [([9,0,9,2],0),([9,0,1,2],1),([9,0,1,2,3],2)]:
        row,v=get(where,2,[[0,0,0,1]],[w])
        ids,g,h,rows,_,u,q,r,full,center=row
        assert not full and valid(ids,rows)
        roots=set(q)-set(r)
        assert len(roots)==count and roots=={i for i,p in rows if not p}
        assert set(dict(rows)[r[0]][1:])==roots
        assert all(not dict(rows)[p] for i,ps in rows for p in ps if p in dict(rows))
        if roots:
            assert not valid(ids,rows[::-1])
        x,y=replay(row,v)
        assert x[:2]==y[:2] and x[0]==r and x[2][1]!=y[2][1]
        print("original",w,"retained",u,"roots",sorted(roots),"scores",x[2],y[2])
