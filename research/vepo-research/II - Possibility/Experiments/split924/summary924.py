from pathlib import Path
import json
for r in map(json.loads,(Path(__file__).parent/'main.log').read_text().splitlines()):
    print(r.get('key'),r.get('total'),r.get('peak'),len(r.get('steps',[])),[(c['extra'],c.get('floors'),c.get('error')) for c in r['cases']])
