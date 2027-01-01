from pathlib import Path
from collections import Counter
import json,sys
from source import fetch
from dictionaries import source_graph
E=Path(__file__).resolve().parent
root=E.parent/'history118'
history=json.loads((root/'results.json').read_bytes())
def loadgraph(tag):
    g,m,n=json.loads((E/(tag+'.json')).read_bytes())
    return g,m,n
if __name__=='__main__':
    cache=json.loads((root/'sources.json').read_bytes())
    for tag,r in history.items():
        w=Counter()
        ids,g,m=source_graph(*(fetch(cache,sys.argv[1],ref) for ref in r['refs']),w)
        assert all(r['schedule']['work'][k]==v for k,v in w.items())
        assert len(ids)==r['schedule']['work']['roots']
        print(tag,len(ids),dict(w),flush=True)
        Path(sys.argv[2],tag+'.json').write_text(json.dumps((g,m,w['file_bits'])))
