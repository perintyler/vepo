from weighted import *
from pathlib import Path
E=Path(__file__).parent
prev=json.loads((E.parent/'workload155'/'weighted.json').read_bytes())
def save(folders):
    out={}
    for t,m,f,g,held,a,b,weights in jobs(folders):
        assert (t+'-'+m) in prev
        out[t+'-'+m]=weights
    print(json.dumps(out,sort_keys=True))
if __name__=='__main__':save(sys.argv[1:])
