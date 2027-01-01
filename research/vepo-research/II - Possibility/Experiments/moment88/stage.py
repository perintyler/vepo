from whole import *
def stage(ids,rows,var):
    index={1<<i:i for i in range(len(ids))}
    result=[]
    for n,t in sorted(rows.items()):
        edges=[]
        for p,v in t.items():
            a,b=v[0][1],v[-1][1]
            for x in bits(a|b):
                lit=0 if (a&b)&x else var[p].bit_length()*(1 if x&b else -1)
                edges.append((index[x],lit))
        result.append(sorted(set(edges)))
    return result
for tag,a,b,files in frames(sys.argv[1:3]):
    var={p:1<<i for i,p in enumerate(p for p,v in files.items() if len(v)==2)}
    print(tag,a,b,flush=True)
    ids,rows=parse(files)
    ans,old,oldvar=json.loads((base/f'whole87/{tag}B.json').read_bytes())
    names=sorted(ids)
    old.sort()
    assert var==oldvar and names==[s.encode() for s,*_ in old]
    assert list(masks({x:rows[x] for x in sorted(rows)},var).values())==[s for _,s,*_ in old]
    graph=stage(ids,rows,var)
    assert all(not lit or old[i][1]>>(abs(lit)-1)&1 for i,v in enumerate(graph) for j,lit in v)
    Path(sys.argv[3],tag+'.json').write_text(json.dumps(graph))
