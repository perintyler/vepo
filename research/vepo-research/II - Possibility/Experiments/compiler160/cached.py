import json,sys
from pathlib import Path
from source import fetch
import workload_orders as tool
E=Path(__file__).resolve().parent
cache=[(json.loads((E.parent/f/"sources.json").read_bytes()),p) for f,p in zip(("obligations11","search14","history118","transfer139"),sys.argv[1:5],strict=True)]
def read(ref):
    for index,folder in cache:
        if ref in index:return fetch(index,folder,ref)
    raise KeyError(ref)
tool.read_snapshot=read
tool.main(sys.argv[5:])
