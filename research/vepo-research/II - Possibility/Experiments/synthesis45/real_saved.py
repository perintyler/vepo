from pathlib import Path
import sys,json
from synthesis import synthesize
from line_edits import compile_family
from dataclasses import asdict
base=Path(__file__).resolve().parent.parent
sys.path.append(str(base/'obligations11'))
from source import fetch,pins,direct
refs=(base/'search14'/'pins.txt').read_text().splitlines()
for key in ('021','604','513','615','402'):
    frame,folder,directory=(pins,'obligations11',sys.argv[1]) if key=='021' else (refs,'search14',sys.argv[2])
    index=json.loads((base/folder/'sources.json').read_bytes())
    print(key,*(frame[int(i)] for i in key),flush=True)
    a,b,t=[fetch(index,directory,frame[int(i)]) for i in key]
    try:
        r=synthesize(a,b,t,max_nodes=16)
    except OverflowError as ex:
        print('cap',ex,flush=True)
        continue
    f=compile_family(a,b)
    assert direct(a,b)(f.materialize(r.mask))
    data=asdict(r)
    data.update(mask=hex(r.mask),bits=len(f.gains),clauses=len(f.clauses),exact=r.exact)
    print(json.dumps(data,sort_keys=True),flush=True)
