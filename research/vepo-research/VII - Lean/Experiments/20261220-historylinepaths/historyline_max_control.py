"""Check filtering with and without omitted classes."""
from historyline_link_control import get
from historyschedule_order_control import valid
from historyreplay_wire_control import replay


def run(where,build=False):
    for w,count in [([9,0,9,2],0),([9,0,1,2],1),([9,0,1,2,3],2)]:
        row,v=get(where,2,[[0,0,0,1]],[w])
        ids,g,h,rows,_,u,q,r,full,center=row
        assert not full and valid(ids,rows)
        dropped=set(q)-set(r)
        assert len(dropped)==count
        path=[]
        i=dict(rows)[r[0]][0]
        while i not in ids:
            path.append(i)
            i=dict(rows)[i][0]
        assert set(path)==dropped and i==v[0]
        assert all(dict(rows)[j][0] in ids for j in r[1:])
        if dropped:
            assert not valid(ids,rows[::-1])
        x,y=replay(row,v)
        assert x[:2]==y[:2] and x[0]==r and x[2][1]!=y[2][1]
        print("original",w,"retained",u,"dropped",sorted(dropped),"scores",x[2],y[2])
