from pathlib import Path
import json

root=Path(__file__).parent
a,b,d=[json.loads((root/(n+'.log')).read_text()) for n in ('stage','alternate','default')]
assert (root/'default.log').read_bytes()==(root.parent/'native738/native.log').read_bytes()
assert all(a[k]==b[k] for k in ('xor','actual','count','nearest_count','rank','distance','compiler','mapping','status'))
assert a['rank']==a['count']-1==8102881639173980159999 and a['actual']==[44,31246,54]
assert a['nearest_count']==d['count']==211344603217920000 and a['minimum']==d['distance']==53
assert a['audit']['source']['image']==b['audit']['source']['image']!=d['audit']['source']['image']
assert a['audit']['input_image']==b['audit']['input_image']==d['audit']['input_image']
assert a['audit']['changed_paths']==b['audit']['changed_paths']
for v in (a,b):
    s=v['audit']['source']
    assert not s['failed'] and s['inverse_feasible'] and len(v['xor'])==57 and len(v['audit']['flips'])==54
    print(v['prefer_true'],len(v['xor']),len(v['old_changes']),len(v['audit']['flips']),len(s['hidden_differences']),s['image'])
print('flip difference',len(set(a['audit']['flips'])^set(b['audit']['flips'])))
lines=(root/'bench.log').read_text().splitlines()
assert len(lines)==26
print(sum(int(line.split(' {')[0].split()[-2]) for line in lines),"selections")
