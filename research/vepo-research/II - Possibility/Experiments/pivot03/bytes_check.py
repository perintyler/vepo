"""Direct checks against an independent full line reconstruction."""
import json,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.append(str(here.parent/'rank02'))
from validator import replay, classify
for row in map(json.loads,(here/'refined.jsonl').read_text().splitlines()):
    if row['name'] != 'brace':
        continue
    for i,(cnt,mask) in enumerate(row['answer']):
        r=row['r']
        if cnt:
            a,b = [classify(replay(x),r) for x in (mask,mask|(1<<i))]
            assert a!=b
            print(r,i,mask,a,b)
