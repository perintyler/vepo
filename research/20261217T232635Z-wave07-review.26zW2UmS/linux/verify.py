import re,json
from pathlib import Path
s=Path('yes.gates.log').read_text().splitlines()
groups=[]
for line in s:
 if line.startswith('rc='):
    break
 if ' Running ' in line or 'Doc-tests ' in line:
    name=line.strip()
 if line.startswith('test result:'):
    counts=list(map(int,re.findall(r'(\d+) (?:passed|failed|ignored|measured|filtered out)',line)))
    groups.append(counts)
    print(name,*counts)
print('workspace groups',len(groups),'totals',list(map(sum,zip(*groups))))
events=[json.loads(x) for x in s if x.startswith('{"event"')]
for e in events:
 d=e.get('diagnostic') or {}
 print(e['event'],e.get('key'),e.get('generation'),e.get('started_generation'),e.get('stale'),d.get('exec',{}).get('exit_code'),e.get('success'),e.get('error'))
assert len([e for e in events if e.get('key')=='other' and e['event']=='started'])==1
assert [(e['generation'],e['stale'],e['diagnostic']['exec']['exit_code']) for e in events if e.get('key')=='client' and e.get('diagnostic')]==[(2,False,1),(3,False,0),(1,True,0)]
assert all(e['diagnostic']['receipt']['retired'] for e in events if e.get('diagnostic'))
assert 'installation input changed' in next(e['error'] for e in events if e.get('key')=='wrong' and e['event']=='failed')
assert all(x=='rc=0' for x in s if x.startswith('rc='))
