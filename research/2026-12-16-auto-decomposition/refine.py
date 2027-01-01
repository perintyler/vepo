"""Post-lock namespace and removal checks. Preserve frozen outputs."""
from schedule import *
from verify import replay

def extra(c):
    # An ambiguous type can be tied to a nearby namespace or a sole surviving declaration.
    # Prefer over-reporting over dropping a tie. Flag moves as atomic for current callers.
    owners=defaultdict(set)
    for p,d in c.defs.items():
        for k in d['+']|d['-']:
            if k[0].isupper():owners[k].add(p)
    add=set()
    moves=[]
    for name,files in sorted(owners.items()):
        if len(files)<2:continue
        possible=[p for p in sorted(files) if name in c.defs[p]['+']]
        vanished=[p for p in sorted(files) if name not in c.defs[p]['+']]
        touched=set()
        for path in c.paths:
            if path in files or not path.endswith('.rb'):continue
            for h in c.hunks[path]:
                if name in tokens(h.plus):
                    if vanished:touched.add(path)
                    qualified=re.findall(r'([A-Z]\w+)::'+name+r'\b',h.plus)
                    local=set(canonical(path).split('/'))
                    def score(x):
                        ns=Path(x).parent.name
                        return (normalize(ns) in [normalize(t) for t in qualified],ns in local)
                    for p in possible:
                        if score(p)==max(map(score,possible)) and name not in c.defs[p]['-']:
                            add.add((p,path))
                if vanished and name in tokens(h.minus):touched.add(path)
        if vanished:
            # Conservatively close the move plus callers across changed paths.
            cohort=sorted(set(files)|touched)
            moves.append(cohort)
            add.update((x,y) for x,y in zip(cohort,cohort[1:]+cohort[:1]))
    return sorted(add-set(c.arcs)),moves

def verify_sets(c,sets,out):
    changes={p:(e[1],e[3]) for p,e in c.files.items()}
    result={'review':replay(B,H,sets,changes)}
    for path,proof in json.loads((out/'proof.json').read_text())['merged'].items():
        changes[path]=(changes[path][0],proof['combined'])
    result['squash']=replay(P,S,sets,changes)
    return result

def refine(out):
    c=Case(B,H)
    r=json.loads((out/'candidate.json').read_text())
    stress=json.loads((out/'stress.json').read_text())
    add,moves=extra(c)
    for h in stress['kwargs']:
        if h['matrix']==[[True,False],[False,True]]:add.append((h['consumer'],h['provider']))
    c.arcs=sorted(set(c.arcs)|set(add))
    groups=r['groups']
    units=landing_order(c,groups,r['reading'])
    # Select a substantive matched Ruby bundle with no outstanding changed-file inputs,
    # no deletes and no unsupported source languages. Prefer the most outgoing links.
    def eligible(u):
        return (len(u)>=2 and any(test(p) for p in u) and all(p.endswith('.rb') and c.files[p][4]=='A' for p in u)
                and not any(a not in u and b in u for a,b in c.arcs)
                and not any(p in u and q not in u for p,q in c.edges))
    ready=[u for u in units if eligible(u)]
    plans={}
    for n in (6,12,15):
        old=json.loads((out/'followup.json').read_text())['combined'][str(n)]
        ix=labelof(old['waves'])
        failures=[[a,b] for a,b in add if ix[a]>ix[b]]
        plan=cut_order(c,units,groups,n)
        if not plan:plans[n]=dict(previous_violations=failures);continue
        labels=labelof(plan['waves'])
        attach=min(labels[q] for qs in stress['filename_only'].values() for q in qs)
        sets=[v[:] for v in plan['waves']]
        sets[attach]=sorted(sets[attach]+c.blocked)
        assert all(labelof(sets)[p]<=labelof(sets)[q] for p,qs in stress['filename_only'].items() for q in qs)
        assert not any(labels[p]>labels[q] for p,q in c.arcs)
        plan.update(previous_violations=failures,attach_at_latest=attach,replay=verify_sets(c,sets,out))
        plans[n]=plan
    # If no isolated component qualifies, consider complete predecessor closures.
    g=nx.DiGraph(c.arcs+c.pairs+[(b,a) for a,b in c.pairs])
    choices=[]
    for src,spec in c.pairs:
        cohort=sorted(nx.ancestors(g,src)|{src})
        if all(p.endswith('.rb') and c.files[p][4]=='A' for p in cohort):
            open_links=sorted((p,q) for p,q in c.edges if p in cohort and q not in cohort)
            choices.append((len(open_links),mass(c,cohort),cohort,open_links))
    _,size,first,obligations=min(choices)
    assert set(first)<=set(plans[6]['waves'][0])
    proof=verify_sets(c,[first,sorted(set(c.files)-set(first))],out)
    return dict(added_arcs=add,moves=moves,eligible=ready,first=first,open_links=obligations,
                first_effort=size,closures=len(choices),proof=proof,plans=plans)
if __name__=='__main__':
    out=Path(sys.argv[1])
    result=refine(out)
    print(len(result['added_arcs']),result['moves'],result['eligible'])
    for k,d in result['plans'].items():print(k,len(d['previous_violations']),d.get('effort'),d.get('attach_at_latest'))
    save(out/'refined.json',result)
