from fan558 import build
from call_inventory import discover
from order_blocks import Work
from source_ordinal import digest
from pathlib import Path
import json
p,_=build()
w=Work()
info,C=discover(p,w)
doc=json.loads(Path(__file__).with_name('retention_proof.json').read_text())
print(len(C),digest([p.mapping,p.clauses+C,doc['requests']]),dict(w))
