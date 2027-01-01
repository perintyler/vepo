"""Parse a complete printed record and recover its label assignments."""
from ast import literal_eval
from historyline_controls import execute
from historyshape_probe_control import faces


def get(where,k,t,s):
    raw="\n".join(execute(where,f"#eval single {k} {t} {s}"))
    if raw=="none":
        return None
    assert raw.startswith("some (")
    fields=literal_eval(raw[5:].replace("true","True").replace("false","False"))
    ids,g,h,rows,w,u,q,r,full,center=fields
    assert w in s and u in faces(w) and full==(w==u) and len(ids)<=k
    naming=dict(zip(w,q,strict=True))
    assert len(set(naming.values()))==len(set(w))
    assert [naming[i] for i in w]==q and [naming[i] for i in u]==r
    from historyschedule_order_control import valid
    assert valid(ids,rows) and all(len(ps)==1 for _,ps in rows)
    nxt={i:p for i,[p] in rows}
    z=[]
    for i in r:
        while i in nxt:
            i=nxt[i]
        z.append(i)
    assert list(dict.fromkeys(z))==ids and len(ids)>=2
    assert len(rows)==len(set(w)) and set(q)==set(dict(rows))
    return fields,z


def run(where,build=False):
    for chain in [[],[20],[21,9,40],[18,31,4,13]]:
        query=f"#eval List.map (fun x => parent 3 x {chain}) {chain}"
        edges=literal_eval("".join(execute(where,query)))
        assert edges==(chain[1:]+[3] if chain else [])
        print(chain,edges)
    assert get(where,1,[],[[4,5]]) is None
