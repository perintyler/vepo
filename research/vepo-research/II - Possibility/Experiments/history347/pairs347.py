from source import fetch
from pathlib import Path
import sys,json
def pairs():
    root=Path(__file__).parent.parent
    hist=(root/'midpoint174'/'history.txt').read_text().splitlines()
    saved={}
    for name,folder in zip(['obligations11','search14'],sys.argv[1:],strict=True):
        ix=json.loads((root/name/'sources.json').read_bytes())
        for ref in ix:
            if ref in hist:
                files=fetch(ix,folder,ref)
                assert saved.setdefault(hist.index(ref),files)==files
    offsets=[96,80,64,48,32,24,16,8,0]
    for a,b in zip(offsets,offsets[1:]):
        print("pair",a,b,hist[a],hist[b],len(saved[a]),len(saved[b]),flush=True)
        yield a,b,saved[a],saved[b]
