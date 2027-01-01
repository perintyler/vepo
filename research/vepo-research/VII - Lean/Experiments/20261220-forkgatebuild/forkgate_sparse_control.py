"""Inspect raw emitted rows and compare every common score."""
from ast import literal_eval
from forkgate_controls import execute
from range_sheet_control import distances


def unpack(lines):
    return tuple(map(literal_eval,lines))


def score(g,rows,tips):
    ext=g+[(x,y) for x,ps in rows for y in ps]
    ds=[distances(ext,x) for x in tips]
    return {d:sum(row[d] for row in ds) for d in set.intersection(*(set(row) for row in ds))}


def run(where,build=False):
    words=[[1,2],[2,1,2],[1,1,2,2],[1,2,1,1,2,1,1]]
    src=f"""#eval do
  for w in {words} do
    for r in [false,true] do
      let p := make r 5 0 w
      IO.println p.rows
      IO.println p.inputs
"""
    lines=execute(where,src)
    print(lines)
    for j in range(8):
        rows,tips=unpack(lines[2*j:2*j+2])
        w,r=words[j//2],j%2
        n=(1+r)*len(w)
        assert [a for a,_ in rows]==list(range(5,5+n+3+r))
        assert len(tips)==n and sum(len(p) for _,p in rows)==2*n+2+r
        assert [p[0] for a,p in rows if a in tips]==w*(1+r)
        assert all(len(ps)<=2 and all(b<a for b in ps) for a,ps in rows)
        for g,d in [([(1,0),(2,0)],0), ([(1,0),(2,3),(3,0)],w.count(2)*(1+r))]:
            values=score(g,rows,tips)
            assert values=={0:2*n+d,5:2*n+r}
            if r:
                assert (values[0]<values[5])==(d==0)
            elif not d:
                assert min(values,key=lambda i:(values[i],-i))==5
    print("8 packets, 16 score maps, lexical tie fails under reversed fresh priority")
