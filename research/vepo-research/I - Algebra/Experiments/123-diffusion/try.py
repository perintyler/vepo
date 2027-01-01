from waves import Batch
from collections import Counter
from pathlib import Path
import json
from mb import _prepare,_search,_order
v,e,b=json.loads(Path(__file__).with_name('case.json').read_text())
batch=Batch(tuple(v),tuple(map(tuple,e)),(),b)
order=tuple(i for i,_ in _order(batch))
for h in (3,4):
    w=Counter()
    low,split,terms=_prepare(batch,h,6,order,w,500000)
    print(h,low,split,w)
    try:
        best,good=_search(h,order,low,split,terms,w,500000)
        print(best,len(good),w)
    except OverflowError as e:print(e,w)
