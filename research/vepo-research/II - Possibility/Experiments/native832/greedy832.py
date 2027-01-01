from main711 import data
import json
from pathlib import Path
sample=json.loads(Path('research/possibility/effect_example.json').read_text())
def active(key):
    return sorted(i for i,s in data(key)[0].items() if s)
assert active('double')==sorted(sample['active'])
print(json.dumps(dict(mapping=sample['mapping'],active=active('greedy')),sort_keys=True))
