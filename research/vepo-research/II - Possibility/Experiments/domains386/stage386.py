import routing_domains as wp
from source import fetch
from pathlib import Path
import sys,json
ix=json.loads((Path(__file__).parent.parent/'obligations11'/'sources.json').read_bytes())
root=sys.argv.pop()
wp.read_snapshot=lambda ref:fetch(ix,root,ref)
wp.main()
