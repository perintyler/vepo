from pathlib import Path
import json
from random import Random
p=Path(__file__).parent.parent/'auto611'
J=set()
for tag in ['old','new']:
    J.update(json.loads((p/(tag+'-native.log')).read_bytes())['domain'])
assert len(J)==617
rng=Random(614)
for j in sorted(J):
    print(f'--reward={j}={10000*rng.randint(-10,10)}')
