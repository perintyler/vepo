"""Map generated IDs bijectively by verified probe contents, retain all other fields."""
import json,sys
from pathlib import Path
def normalize(path):
    doc=json.loads(Path(path).read_text())
    roles={doc['base']:'base'}
    for pin,fields in doc['meta'].items():
        assert all(x['delta_id']==pin for x in fields)
        roles[pin]={'// 0\n':'true','// 00\n':'false'}[fields[1]['content']]
    assert len(roles)==3 and len(set(roles.values()))==3
    for tag,phase in doc['phases'].items():
        assert [roles[row['delta_id']] for row in phase['warm']['report']['results']]==['true','false','true']
    assert doc['phases']['normal']['warm']['report']==doc['phases']['restored']['warm']['report']
    def visit(v):
        if isinstance(v,dict): return {roles.get(k,k):visit(x) for k,x in v.items()}
        if isinstance(v,list): return list(map(visit,v))
        return roles.get(v,v)
    return visit(doc)
a,b=map(normalize,sys.argv[1:])
assert a==b
print(json.dumps(a,sort_keys=True,indent=2))
