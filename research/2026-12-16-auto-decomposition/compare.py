"""Post-lock diagnostics. Read previous path labels and anonymous revision IDs only."""
from plan import *
import hashlib,sys,itertools
def history_stats(owners,thread,loads):
    by_rev=defaultdict(set)
    by_packet=Counter()
    packet_rev=defaultdict(set)
    for item in thread:
        p=item['path']
        for i in owners[p]:
            by_rev[item['revision']].add(i)
            packet_rev[i].add(item['revision'])
            by_packet[i]+=1
    assert len(thread)==43 and len(by_rev)==28
    return dict(root_findings=len(thread),revisions=len(by_rev),single=sum(len(g)==1 for g in by_rev.values()),
                total_touches=sum(map(len,by_rev.values())),max_touches=max(map(len,by_rev.values())),
                sum_routed_effort=sum(sum(loads[i] for i in g) for g in by_rev.values()),
                per_packet={i:[by_packet[i],len(packet_rev[i])] for i in sorted(by_packet)})
def prior(c,old,thread):
    keys=[s['id'] for s in old['slices']]
    owners={e['path']:[keys.index(i) for i in e['owners']] for e in old['paths']}
    assert set(owners)==set(c.files)
    loads=[0]*len(keys)
    shared=[p for p,v in owners.items() if len(v)>1]
    tip=raw(H+'^',H)
    for p,v in owners.items():
        if len(v)==1:loads[v[0]]+=c.size[p]
        elif p in tip:
            for i,(a,b) in zip(v,[(B,H+'^'),(H+'^',H)]):
                loads[i]+=20+sum(x.mass for x in regions(a,b,p))
        else:
            assert p.endswith('/databricks_export_mount.rb') and c.hunks[p][0].mass==2
            loads[v[0]]+=22
            loads[v[1]]+=c.size[p]-2
    options=[]
    for pick in itertools.product(*[owners[p] for p in shared]):
        sel={p:v[0] for p,v in owners.items()}
        sel.update(zip(shared,pick))
        groups=[sorted(p for p,v in sel.items() if v==i) for i in range(len(keys))]
        options.append(evaluate(c,groups))
    coll={k:[min(m[k] for m in options),max(m[k] for m in options)] for k in ('cuts','arc_cuts','split_tests','later_cut','landing_sets','peak')}
    return dict(shared=shared,owners=keys,loads=loads,peak=max(loads),effort=sum(loads),
                primary_owner_bounds=coll,history=history_stats(owners,thread,loads))
def compare(out,other):
    c=Case(B,H)
    old=json.loads((other/'plan.json').read_text())
    assert [old[k] for k in ['base','head','parent','landed']]==[B,H,P,S]
    thread=json.loads((other/'routing.json').read_text())
    runs=json.loads((out/'main-runs.json').read_text())
    prior_data=prior(c,old,thread)
    print(prior_data)
    for k,v in runs.items():
        groups=v['groups']
        # Use whole-file primary owners for thread assignment.
        v['hist']=history_stats({p:[i] for p,i in labelof(groups).items()},thread,[mass(c,g) for g in groups])
        if k in ['static-13','static-16','paired_path-13','paired_first-13']:print(k,v['hist'])
    data=dict(prior=prior_data,history={k:r['hist'] for k,r in runs.items()},
              inputs={k:hashlib.sha256((other/k).read_bytes()).hexdigest() for k in ('plan.json','routing.json')},
              opaque_findings=sum(t['path'] in c.blocked for t in thread))
    save(out/'comparison.json',data)
if __name__=='__main__':compare(*map(Path,sys.argv[1:]))
