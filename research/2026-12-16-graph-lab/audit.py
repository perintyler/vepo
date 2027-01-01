"""Validate the JSON evidence without running candidate code."""
import json, itertools, hashlib, collections
from pathlib import Path
root=Path(__file__).resolve().parent
def read(key):
    return json.loads((root/(key+'.json')).read_text())
r=read('rollback')
assert len(r['rows'])==16
assert all(v['requests']==len(v['trips']) for v in r['rows'].values())
assert [k for k,v in r['rows'].items() if v['requests']>8]==['ABC']
assert r['rows']['ABCD']['requests']==6
assert sum(cmd[0]=='compose' for cmd,out in r['calls'])==11
print('16 dashboard views, 11 Vepo compositions, one over budget')
p=read('promises')
assert p['overlap']['feasible']['ABC']==['PQX']
assert p['distinct']['feasible']['ABC']==[]
for mode in p.values():
    assert len(mode['checks'])==32
    for key,states in mode['feasible'].items():
        assert set(states)=={s for s,outcome in mode['checks'].items() if set(key)<=set(outcome)}
    assert not set(mode['feasible']['ABC']) & set(mode['proposed'])
print('2 bounded models, 32 possible selections each')
c=read('choices')
for paths in (c['paths'],c['paths']+c['held']):
    classes={tuple(row['results'][path] for path in paths) for row in c['rows'].values()}
    print(len(paths),'disputed and control paths,',len(classes),'observed classes')
    assert len(classes)==(8 if paths==c['paths'] else 9)
for name,row in c['rows'].items():
    assert all(row['results'][k]==v for k,v in c['controls'].items())
    node=c['decision']
    steps=0
    while 'ask' in node:
        steps+=1
        node=node[str(int(row['results'][node['ask']]))]
    assert steps==3 and name in node['refs']
o=read('order')
assert o['databases']==37 and len(o['counterexample']['divergent_orders'])==4
assert all(t['status']=='equivalent_for_projection' for t in o['pair_checks'].values())
prices={}
for v in o['cases']['three_way']['runs'][1:]:
    k=''.join(e['migration'] for e in v['applied'])
    prices[k]=v['business']['members'][0][2]
    assert prices[k]==(80 if k.endswith('C') else 100)
assert len(prices)==6
print('Member 1 prices by rollout',prices)
d=read('contracts')
assert d['minimal_sibling_sets']==[['ceil'],['adjust','enable']]
assert len(d['rows'])==29
assert d['test_sha256']==hashlib.sha256(d['donor_test']['test_invoice.py'].encode()).hexdigest()
for row in d['rows']:
    for key in ('with_actor','without_actor'):
        t=row[key]
        if 'attempts' in t:
            assert len(t['attempts'])==2 and t['attempts'][0]==t['attempts'][1]
            assert all(a.get('test_sha256',d['test_sha256'])==d['test_sha256'] for a in t['attempts'])
print(d['subprocesses'],'Python children. Outcomes with tariff',dict(collections.Counter(r['with_actor']['state'] for r in d['rows'])))
b=read('borrow')
assert b['minimal']==d['minimal_sibling_sets']
assert len(b['results'])==16 and all(t['runs'][0]==t['runs'][1] for t in b['results'])
assert all(v['test_sha256']==b['sha256']==d['test_sha256'] and not v['discovered'] for t in b['results'] for v in t['runs'])
print('Vepo donor and independent tests agree on minimal sibling sets',b['minimal'])
tests=read('recipe-results')
assert len(tests)==99 and sum(r['passed'] for r in tests)==10 and all(r['passed']==r['expected'] for r in tests)
assert not any(r['passed'] for r in tests if r['candidate']=='hide_everything')
print('All nine exported checks agree with candidate shortlists plus negative control')
