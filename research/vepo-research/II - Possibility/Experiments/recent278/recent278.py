from fixed273 import fetch
from transaction_spectrum import spectrum, Work
from pathlib import Path
import sys,json
from unittest.mock import patch
from math import prod

def read(args):
    root=Path(__file__).parent.parent
    hist=(root/'midpoint174'/'history.txt').read_text().splitlines()
    allfiles={}
    for name,folder in zip(['obligations11','search14'],args,strict=True):
        ix=json.loads((root/name/'sources.json').read_bytes())
        for ref in ix:
            if ref not in hist:continue
            files=fetch(ix,folder,ref)
            assert allfiles.setdefault(hist.index(ref),files)==files
    for label,I in zip("EFGHI",[(96,80,64,48,32),(32,24,16,8,0),(96,80,64,48,32,24,16,8,0),(96,48,0),(16,0)]):
        donors=[allfiles[i]for i in I]
        print(label,I,[hist[i]for i in I],flush=True)
        yield label,donors

if __name__=='__main__':
    for label,donors in read(sys.argv[1:]):
        paths=set().union(*donors)
        n=prod(len({d.get(p,b'')for d in donors})for p in paths)
        print("raw",len(paths),n)
        w=Work()
        try:
            with patch("transaction_spectrum.Work",return_value=w):
                print("pass",label,spectrum(donors),flush=True)
        except (ValueError,OverflowError) as e:
            print("stop",label,type(e).__name__,str(e),w,flush=True)
