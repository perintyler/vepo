"""Count fresh IDs against both the exact and length-only formulas."""
from historyschedule_order_control import valid,get


def run(where,build=False):
    tight=0
    for w in [[0,1],[0,0,1],[3,4,9],[10,40,20,50]]:
        row,v=get(where,len(set(w)),[],[w])
        ids,g,h,rs=row[:4]
        assert valid(ids,rs) and len(rs)==len(set(w))+2*len(v)+3<=3*len(w)+3
        assert min(dict(rs))>max(i for e in g+h for i in e)
        tight+=len(rs)==3*len(w)+3
    assert tight
    print("four schedules with exact counts, length bound attained",tight)
