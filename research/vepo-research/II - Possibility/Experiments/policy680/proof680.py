import json
from pathlib import Path
from unite677 import cached
from cert678 import certificate
from minimum676 import anchor
m,M=cached()
a,b=anchor()
z,=a.reference[10,2195,14]
mapping=json.loads(Path('research/possibility/lift_example.json').read_bytes())['mapping']
print(json.dumps(dict(mapping=mapping,mandatory=sorted(m),choices=list(map(sorted,M)),
    competitors=[[list(q),sorted(z.symmetric_difference(bits))] for q,bits in certificate().items()]),sort_keys=True))
