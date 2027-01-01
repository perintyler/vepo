from attachment_check import *
from source import fetch
import sys
root=Path(__file__).parent
ix=json.loads((root.parent/'obligations11'/'sources.json').read_bytes())
D=[fetch(ix,sys.argv[1],r)for r in REFS]
try:check(*D,json.loads(Path("research/possibility/visits.json").read_bytes()))
except ValueError as e:
    assert "detached" in str(e);print("control",e,file=sys.stderr)
else:raise AssertionError
raw=(root/"attached.json").read_bytes()
result=check(*D,json.loads(raw))
print(json.dumps(dict(result,sha256=sha256(raw).hexdigest()),sort_keys=True))
