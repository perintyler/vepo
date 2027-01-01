"""Post-lock alternatives and failure controls."""
from schedule import *
from verify import replay
import statistics

def rejected(base,head,sets,changes):
    try:replay(base,head,sets,changes)
    except AssertionError:return True
    return False

def followup(out):
    c=Case(B,H)
    r=json.loads((out/'candidate.json').read_text())
    probes=json.loads((out/'stress.json').read_text())
    groups=r['groups']
    delta={p:(e[1],e[3]) for p,e in c.files.items()}
    assert rejected(B,H,[groups[0][1:]]+groups[1:],delta)
    assert rejected(B,H,[groups[0]+groups[0][:1]]+groups[1:],delta)
    flip=next(p for p,(mode,oid) in delta.items() if mode=='100644' and p in c.paths)
    assert rejected(B,H,groups,{**delta,flip:('100755',delta[flip][1])})
    assert rejected(P,S,groups,delta)
    # Joint alternative. Strengthen precedence with explicit two-way API incompatibilities.
    # Seek an acyclic set of landing batches whose review units are also those batches.
    for probe in probes['kwargs']:
        if probe['matrix']==[[True,False],[False,True]]:
            u,v=probe['provider'],probe['consumer']
            c.arcs=sorted(set(c.arcs)|{(u,v),(v,u)})
    units=landing_order(c,groups,r['reading'])
    alt={}
    for n in (6,12,15):
        d=cut_order(c,units,groups,n)
        if not d:continue
        labels=labelof(d['waves'])
        # Treat opaque references as a latest-possible attachment bound, not release approval.
        attach=min(labels[q] for qs in probes['filename_only'].values() for q in qs)
        sets=[v[:] for v in d['waves']]
        sets[attach]=sorted(sets[attach]+c.blocked)
        assert all(labelof(sets)[p]<=labelof(sets)[q] for p,qs in probes['filename_only'].items() for q in qs)
        land=delta.copy()
        for path,proof in json.loads((out/'proof.json').read_text())['merged'].items():
            land[path]=(delta[path][0],proof['combined'])
        rec=dict(review=replay(B,H,sets,delta),squash=replay(P,S,sets,land))
        d.update(attach_at_latest=attach,replay=rec)
        alt[n]=d
    # Same initial model for comparable scores.
    c.arcs=[tuple(e) for e in json.loads((out/'main-inputs.json').read_text())['precedence']]
    for d in alt.values():d['same_metrics']=evaluate(c,d['waves']+[c.blocked])
    cost={}
    paired=json.loads((out/'main-runs.json').read_text())['paired_path-13']['groups']
    for name,gs in [('static',groups),('paired_path',paired)]:
        cost[name]={}
        for context in (0,10,20,40,80):
            ls=[sum(c.size[p]-20+context for p in g) for g in gs]
            cost[name][context]=dict(peak=max(ls),max_over_mean=round(max(ls)/statistics.mean(ls),3))
    return dict(rejected=['missing path','duplicate path','mode drift','stale head overlay on squash parent'],
                combined=alt,context=cost)
if __name__=='__main__':
    out=Path(sys.argv[1])
    result=followup(out)
    print(result['context'])
    for k,d in result['combined'].items():
        print(k,d['attach_at_latest'],d['same_metrics'])
    save(out/'followup.json',result)
