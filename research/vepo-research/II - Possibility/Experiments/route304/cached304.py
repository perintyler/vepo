from visit_route import *
from source import fetch
import sys
root=Path(__file__).parent
ix=json.loads((root.parent/'obligations11'/'sources.json').read_bytes())
raw=(root/'visits.json').read_bytes()
plan=json.loads(raw)
result=replay(*(fetch(ix,sys.argv[1],r)for r in REFS),plan,Work())
print(json.dumps(dict(result,sha256=sha256(raw).hexdigest()),sort_keys=True))
