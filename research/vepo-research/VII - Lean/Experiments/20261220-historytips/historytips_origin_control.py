"""Parse a complete printed record and recover its label assignments."""
from ast import literal_eval
from historytips_controls import execute
from historyshape_probe_control import faces


def get(where,k,t,s):
    raw="\n".join(execute(where,f"#eval compact {k} {t} {s}"))
    if raw=="none":
        return None
    assert raw.startswith("some (")
    fields=literal_eval(raw[5:].replace("true","True").replace("false","False"))
    ids,g,h,rows,w,u,q,r,full,center=fields
    assert w in s and u in faces(w) and full==(w==u) and len(ids)<=k
    naming=dict(zip(w,q,strict=True))
    assert len(set(naming.values()))==len(set(w))
    assert [naming[i] for i in w]==q and [naming[i] for i in u]==r
    z=[dict(rows)[i][0] for i in r]
    assert list(dict.fromkeys(z))==ids and len(ids)>=2
    assert len(rows)==len(set(w)) and set(q)==set(dict(rows))
    return fields,z


def run(where,build=False):
    a,z=get(where,2,[],[[5,5],[3,3,9]])
    assert a[4]==[3,3,9] and not a[8] and len(z)==2
    b,y=get(where,2,[[0,0,0,1]],[[77,14,2,4]])
    assert not b[8] and len(y)==3
    assert get(where,1,[],[[4,5]]) is None
    print("shortest assignments",z,y,"empty cap control")
