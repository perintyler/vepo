from pathlib import Path
import json,re
logs=Path(__file__).resolve().parent/'linux'
def read(name): return (logs/name).read_text()
positive=read('yes.gates.log')
negative=read('no.gates.log')
for mode,gate in [('yes',positive),('no',negative)]:
    setup=read(mode+'.setup.log')
    assert '7734cbc3a323010a68550c624e07a0f270a4056c' in setup and '63e0f6f95df02ec57c28ccd16479a665dec5649832e53ef508f8388a02fd4ff1' in setup
    assert '37d0d754004cb298888ebbf020e8e7afd0db90f031da7626deb4ce1d0a280a56  target/debug/vepo' in gate
    inspect=read(mode+'.inspect.log')
    assert all(x+'_rc=0' in inspect for x in ('status','hashcheck','reverse')) and ' - fuse vepo-' not in inspect
    print(mode,'verified identities, source, mount observations')
assert "test '!' -e /dev/fuse" in negative and 'VEPO_TEST_NO_FUSE=1' in negative and 'test virtual_source_requires_fuse ... ok' in negative
routing,rest=positive.split('\nrc=0',1)
assert len(re.findall(r'^test .* \.\.\. ok$',routing,re.M))==34
ignored=re.findall(r'^test (\S+) \.\.\. ignored',routing,re.M)
assert len(ignored)==4 and all('test '+name+' ... ok' in rest for name in ignored)
print('Routing 34 ok including the early-return control. All four ignored proofs executed. Separate negative control verified.')
events=[json.loads(l) for l in positive.splitlines() if l.startswith('{"event"')]
baseline=json.loads(next(json.loads(l) for l in positive.splitlines() if l.startswith('{"jsonrpc"'))['result']['content'][0]['text'])
assert baseline['passed']
attempts=set()
for e in baseline['events']+events:
    if d:=e.get('diagnostic'):
        assert e['integrated']==d['delta_id'] and d['receipt']['retired']
        a=d['receipt']['attempt']
        assert a not in attempts
        attempts.add(a)
        print(e['key'],e['generation'],e['stale'],d['exec']['exit_code'],e['integrated'],a)
c=[e for e in events if e.get('diagnostic') and e['key']=='client']
assert [(e['generation'],e['stale'],e['diagnostic']['exec']['exit_code']) for e in c]==[(2,False,1),(3,False,0),(1,True,0)]
b,f,a=c
assert a['inputs'][0]!=b['inputs'][0]==f['inputs'][0] and a['inputs'][1]==b['inputs'][1]!=f['inputs'][1]
assert sum(e['event']=='started' and e['key']=='other' for e in events)==1
assert [e['success'] for e in events if e['event']=='summary']==[True,False] and 'installation input changed' in events[-2]['error']
w=read('two.witness.log')
held=w.split(' release ')[0]
assert held.count(' ready ')==2 and len(set(re.findall(r"label': '(vepo-[a-f0-9]+)'",held)))==2
assert all(str(x) in held for x in ('answer = 7','answer = 42'))
for mode in ['overlap','cli-open','mcp-open','mcp-eof','cli-cancel','mcp-cancel']:
    assert mode+' PASS' in w and mode+' rc=0' in w
print('6 independent witnesses verified, distinct ready mounts before first release')
