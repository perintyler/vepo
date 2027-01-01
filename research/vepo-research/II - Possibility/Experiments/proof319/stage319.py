from source import fetch
from visit_proof import *
import sys
ix=json.loads((HERE.parent/'obligations11'/'sources.json').read_bytes())
D=[fetch(ix,sys.argv[1],ref)for ref in REFS]
record=json.loads(Path("research/possibility/attached.json").read_bytes())
cores=json.loads((HERE/'proof_cores.json').read_bytes())
print(json.dumps(prove(*D,record,cores),sort_keys=True))
