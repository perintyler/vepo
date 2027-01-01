from item_family import *
from order_blocks import Work
from source import fetch
from visit_route import REFS
import json,sys
base=Path(__file__).parent.parent
ix=json.loads((base/'obligations11'/'sources.json').read_bytes())
old,new=[fetch(ix,sys.argv[1],r)for r in REFS]
w=Work()
P,V,B=segments(old,new,w)
print('segments',len(V),len(B),w)
C=relation(old,new,P,B,w)
print('relation',len(C),w)
data=json.loads((base/'certificate317'/'data.json').read_bytes())
assert data['p']==V
assert data['b']==[[[g,len(buf)]for g,buf in row]for row in B]
assert data['c']==list(map(list,C))
print("same")
plan=json.loads(Path("research/possibility/attached.json").read_bytes())
times=recover(P,V,B,C,plan)
print('replay',len(times),max(times.values()))
stream=next(iter(plan['fragments'].values()))
stream[0][1]+=1
try:recover(P,V,B,C,plan)
except ValueError:print("tamper rejected")
else:raise AssertionError
