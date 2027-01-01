from pathlib import Path
import json
base=Path(__file__).resolve().parent
pins="""    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    615 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    402 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b"""
cert={}
for line in pins.splitlines():
    tag,old,new=line.split()
    if tag=='021':count,rows=json.loads((base.parent/'match99/match.json').read_bytes())
    else:
        _,_,_,counts,i=json.loads((base.parent/f'back89/{tag}.json').read_bytes())
        count=counts[i]
        rows=json.loads((base.parent/f'relative91/{tag}main.json').read_bytes())[-1]
    cert[tag]=dict(old=old,new=new,expected=count,rows={int(k).bit_length():v for k,v in rows.items()})
(base/'dictionaries.json').write_text(json.dumps(cert,indent=2,sort_keys=True)+'\n')
