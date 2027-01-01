from panel795 import *
from pathlib import Path
for row in (Path(__file__).with_name('new.log')).read_text().splitlines()[:2]:
    obj=json.loads(row)
    args=data(obj['name'])
    a=Direct(*args,delay=8)
    d=obj['d']
    m=len(args[-1])
    _,needed=a.result.gradient(d,m,Budget())
    opt=Budget()
    score=a.result.optimize(d,needed,[j%13-6 for j in range(m)],opt)
    assert score==obj['minimum']
    print(obj['name'],score,dict(opt),obj['opt'])
    del a,needed
    gc.collect()
