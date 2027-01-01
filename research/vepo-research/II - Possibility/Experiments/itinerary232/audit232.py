from graph213 import allcases
from overlay_menu import Overlay
from itinerary import schedule
from collections import Counter
from pathlib import Path
import json,sys
history={}
for line in (Path(__file__).parent.parent/'switch226'/'main.log').read_text().splitlines():
    if line.startswith('graph'):
        _,t,kind,z=line.split(' ',3)
        history[t,kind]=json.loads(z)
for t,ids,files in allcases(sys.argv[1:]):
    service=Overlay(*files)
    for kind in ['single','cycle']:
        s,h,B,p,rows=history[t,kind]
        assert s==[b.bit_count()for b in service.groups.units]
        assert B==service.bases
        names=[service.names(m)for m in h]
        for fee,cost,*_ in rows:
            out=schedule(service,names,fee)
            assert out['total']==cost
            for step in out['steps']:
                assert sum(len(files[2].get(p,b''))for p in step['overlay'])==step['overlay_bytes']
            print(t,kind,fee,cost,dict(out['work']),flush=True)
    print('total',t,ids,service.parser,service.work,flush=True)
