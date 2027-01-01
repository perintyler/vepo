from main711 import data
from pathlib import Path
import json
x=data('double')[0]
doc=json.loads(Path('research/possibility/lift_example.json').read_bytes())
print(json.dumps(dict(mapping=doc['mapping'],active=sorted(i for i in x if x[i]))))
