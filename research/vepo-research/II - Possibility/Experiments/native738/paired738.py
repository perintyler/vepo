from pathlib import Path
import json
root=Path(__file__).parent
a,b=[json.loads((root/(n+'.log')).read_text()) for n in ('stage','alternate')]
assert all(a[k]==b[k] for k in ('xor','actual','count','rank','distance','compiler'))
assert a['rank']==a['count']-1 and a['actual']==[44,23864,53]
for k in ('input_image','flips','changed_paths'):
    assert a['audit'][k]==b['audit'][k]
assert a['audit']['source']['image']==b['audit']['source']['image']
assert set(a['audit']['active'])^set(b['audit']['active'])==set(a['old_changes'])^set(b['old_changes'])
for v in (a,b):
    s=v['audit']['source']
    assert not s['failed'] and s['inverse_feasible']
    print(v['prefer_true'],len(v['xor']),len(v['old_changes']),len(v['audit']['flips']),len(s['hidden_differences']),s['image'])
lines=(root/'bench.log').read_text().splitlines()
assert len(lines)==26
print(sum(int(line.split(' {')[0].split()[-1]) for line in lines),"selections")
