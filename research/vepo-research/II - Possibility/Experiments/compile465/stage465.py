import json,sys
from pathlib import Path
import spelling_source
from source import fetch
ix=json.loads((Path(__file__).parent.parent/"obligations11/sources.json").read_bytes())
root=sys.argv.pop(1)
spelling_source.read_snapshot=lambda r:fetch(ix,root,r)
import spelling_compile
spelling_compile.main()
