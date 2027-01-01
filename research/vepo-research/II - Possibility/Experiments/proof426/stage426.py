import json,sys
from pathlib import Path
import spelling_source
from source import fetch
ix=json.loads((Path(__file__).parent.parent/"obligations11/sources.json").read_bytes())
spelling_source.read_snapshot=lambda r:fetch(ix,sys.argv[1],r)
import spelling_schedule
spelling_schedule.main()
