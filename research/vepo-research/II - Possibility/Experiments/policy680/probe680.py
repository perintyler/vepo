from policy_proof import Policy
from minimum676 import anchor
from pathlib import Path
import json
a,b=anchor()
proof=json.loads(Path(__file__).with_name("lift_policy.json").read_text())
ix=Policy(a.x,b,a.F,a.D,a.K,proof)
print(len(ix.rows),len(ix.answers),dict(ix.work))
