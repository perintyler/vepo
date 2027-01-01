"""Post-lock contract probes. Python text scanner only. Never run or import Core."""
from plan import *
import sys

def args(txt,pos):
    # Conservative for these examples. Not a Ruby parser. Reject non-flat definitions.
    start=pos
    depth=0
    result=[]
    for i in range(pos,len(txt)):
        x=txt[i]
        if x in '([{':depth+=1
        if x in ')]}':depth-=1
        if depth<0 or (depth==0 and x==','):
            result.append(txt[start:i].strip())
            start=i+1
            if depth<0:return result
    return []

def scan(txt,kind):
    found=defaultdict(list)
    for m in re.finditer(kind+r'([a-z_][a-z_0-9]*[!?]?)\(',txt):
        fields=args(txt,m.end())
        keys={f.split(':')[0] for f in fields if re.match(r'^\w+:(?!:)',f)}
        req={f[:-1] for f in fields if re.fullmatch(r'\w+:',f)}
        if any(f.startswith('**') for f in fields):continue
        found[m[1]].append((txt[:m.start()].count('\n')+1,keys,req))
    return found

def probes(c,r):
    defs=defaultdict(set)
    calls=defaultdict(set)
    data={}
    for p in c.paths:
        if test(p) or not p.endswith('.rb'):continue
        old,new=[content(p,oid).decode() for oid in c.files[p][2:4]]
        data[p]=(scan(old,r'\bdef\s+(?:self\.)?'),scan(new,r'\bdef\s+(?:self\.)?'),scan(old,r'\.'),scan(new,r'\.'))
        for d in data[p][:2]:
            for k in d:defs[k].add(p)
        for d in data[p][2:]:
            for k in d:calls[k].add(p)
    hazards=[]
    for name,providers in sorted(defs.items()):
        if len(providers)!=1 or name not in calls:continue
        p=next(iter(providers))
        old,new=data[p][:2]
        if len(old[name])!=1 or len(new[name])!=1:continue
        prev=old[name][0];nxt=new[name][0]
        delta=nxt[2]-prev[1]
        if not delta:continue
        for q in sorted(calls[name]-{p}):
            before,after=data[q][2:]
            if len(before[name])!=1 or len(after[name])!=1:continue
            a,b=before[name][0],after[name][0]
            if not (prev[2]<=a[1] and nxt[2]<=b[1] and delta.isdisjoint(a[1])):continue
            result=dict(method=name,provider=p,consumer=q,required=sorted(delta),
                        provider_lines=[prev[0],nxt[0]],consumer_lines=[a[0],b[0]],
                        # uses which pass required keywords and add no unknown ones
                        matrix=[[d[2]<=u[1]<=d[1] for u in (a,b)] for d in (prev,nxt)],
                        precedence=[(p,q) in c.arcs,(q,p) in c.arcs],
                        waves={n:[labelof(w['waves'])[x] for x in (p,q)] for n,w in r['waves'].items() if w})
            hazards.append(result)
    # Unknown opaque edges. A filename-derived Ruby constant may still appear in clear consumers.
    missing={}
    for p in c.blocked:
        if test(p) or not p.endswith('.rb'):continue
        constant=''.join(x.capitalize() for x in stem(p).split('_'))
        users=[q for q in c.paths if any(constant in tokens(h.plus) for h in c.hunks[q])]
        if users:missing[p]=users
    # Independently check a provider method reachable from a caller.
    selected=next(h for h in hazards if h['method']=='ensure_table_on_share!')
    assert selected['matrix']==[[True,False],[False,True]]
    p=selected['provider'];q=selected['consumer']
    route=r['optional_split']['route']
    assert p==route['path']
    a,b=route['regions']
    assert any(h.k<selected['provider_lines'][1]<=h.l for h in c.hunks[p][a:b])
    # Newly introduced method versus the existing method with a new keyword
    name='assert_share_contents!'
    assert not data[p][0][name] and data[p][1][name] and data[q][3][name]
    assert (p,q) in c.arcs
    return dict(kwargs=hazards,filename_only=missing,added_method=dict(provider=p,consumer=q,
        name=name,line=data[p][1][name][0][0],call=data[q][3][name][0][0],
        with_base_provider=False,with_head_provider=True))

if __name__=='__main__':
    out=Path(sys.argv[1])
    c=Case(B,H)
    r=json.loads((out/'candidate.json').read_text())
    d=probes(c,r)
    print(d)
    save(out/'stress.json',d)
