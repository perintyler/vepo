"""Read-only second samples under the pre-existing local research directory.
No text, usernames, individual command histories or path inventories in output."""
import json, sys, hashlib
from pathlib import Path
from collections import Counter, defaultdict
root=Path(sys.argv[1]).resolve()
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def lines(p):
    data=p.read_bytes()
    print(p.name,hashlib.sha256(data).hexdigest())
    return list(map(json.loads,data.splitlines()))
entries=lines(root/'events.jsonl')
starts=[e['id'] for e in entries if e['event']=='started']
finished=[e for e in entries if e['event']=='finished']
print('paired',Counter(starts)==Counter(e['id'] for e in finished),len(set(starts)),len(finished))
print('outcomes',Counter(e['outcome'] for e in finished))
print('files hashed per finish',Counter(len(e['sha256']) for e in finished))
print('revision looks like bare full Git SHA',sum(len(e['revision'])==40 and set(e['revision'])<=set('0123456789abcdef') for e in finished))
print('distinct revisions',len({e['revision'] for e in finished}))
h=defaultdict(set)
status=Counter()
for e in finished:
    for name,expected in e['sha256'].items():
        f=(root/name).resolve()
        h[name].add(expected)
        if root not in f.parents or not f.is_file(): status['unavailable']+=1
        elif sha(f)==expected:status['same']+=1
        else:status['changed']+=1
print('file mentions',status,'unique paths',len(h),'paths with multiple hashes',sum(len(v)>1 for v in h.values()))
for task in ('hash','independent','plans'):
    a=lines(root/'2026-12-16-behavior-pilot/out_field'/(task+'.jsonl'))
    assert all(r['actual']==r['expected'] and r['executed'] for r in a)
    bykey=defaultdict(list)
    byid=defaultdict(set)
    for r in a:
        byid[r['method'],r['id']].add(r['actual'])
        if r['method']!='ordinary':
            bykey[r['key']].append(r)
    for key,group in bykey.items():
        assert sorted((r['method'],r['attempt']) for r in group)==[('git',1),('git',2),('vepo',1),('vepo',2)]
        assert len({(r['actual'],json.dumps(r['observed'],sort_keys=True)) for r in group})==1
        assert len({r['payload'] for r in group})==2
        for n in (1,2):
            assert len({(r['payload'],json.dumps(r['replay'],sort_keys=True)) for r in group if r['attempt']==n})==1
        assert all(bool(r['replay'])==(r['attempt']==2) for r in group)
    print('all views have two payloads, replay only in second')
    print(len(bykey),'four-way agreements, distinct observations',len({json.dumps(r['observed'],sort_keys=True) for r in a}),
          'method + id with >1 actual',sum(len(v)>1 for v in byid.values()))
    if task=='hash':
        print('hash',[(k,g[0]['observed']['pre'],list(g[0]['observed']['upstream'].values())) for k,g in bykey.items()])
