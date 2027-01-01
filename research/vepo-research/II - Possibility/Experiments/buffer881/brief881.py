from buffer881 import *
from itertools import groupby
for key,pair in groupby(map(json.loads,(E/'main.log').read_text().splitlines()),lambda r:r['key']):
    a,b=pair
    assert (a['kind'],b['kind'])==('table','symbolic')
    for t in ('distance','peak','volume','start','endbits','active','rank','lo','hi','target'):
        if t in a and t in b:assert a[t]==b[t],t
    for r in (a,b):
        print(key,r['kind'],r['stage'],r.get('distance'),r.get('peak'),r.get('volume'),len(r.get('steps',[])),
              r.get('packing',{}).get('attained'),str(r.get('error',''))[:140])
