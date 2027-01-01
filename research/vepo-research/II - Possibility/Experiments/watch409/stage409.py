from source import fetch
from pathlib import Path
import json,sys
import watch_family as w
ix=json.loads((Path(__file__).parent.parent/'obligations11'/'sources.json').read_bytes())
root=sys.argv.pop()
w.read_snapshot=lambda ref:fetch(ix,root,ref)
if hasattr(w,"main"):
    w.main()
else:
    for version in range(2):
        print(w.synthesize(w.NAMES,w.corpus(version))[1])
