from pathlib import Path
import json
def normalize(p):
    pins={}
    def visit(x):
        if isinstance(x,list):return [visit(y) for y in x]
        if not isinstance(x,dict):return x
        return {k:(pins.setdefault(v,len(pins)) if k in ('delta_id','pin') else visit(v)) for k,v in x.items()}
    data=visit(json.loads(p.read_text()))
    assert len(pins)==18
    print(len(pins),sum(len(r['adapter']['report']['results']) for r in data.values()))
    return data
here=Path(__file__).parent
assert normalize(here/'payload1.json')==normalize(here/'payload2.json')
