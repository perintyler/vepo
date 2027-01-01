"""Conventional control. One-off reader of raw logs, no imported dataset, labels or manifest."""
from pathlib import Path
import re, json
p=Path(__file__).parent
def transcript(name):
    return (p/name).read_text()
def ordinary():
    for state in ['B','C','O','CO']:
        s=transcript('out/'+state+'-shared-preserve.log')
        beta=re.search(r'^verification (\d+)',s,re.M)[1]
        land=re.search(r'^land (\d+).*before b\'(\w+).*after b\'(\w+)',s,re.M)
        replay=re.search(r'^replay (\d+)',s,re.M)[1]
        peer=[]
        for f in ['out/'+state+'-shared-queue_write.log','next/'+state+'-shared-queue_preserve.log']:
            v=next(json.loads(line) for line in transcript(f).splitlines() if line.startswith('{"args": ["logs"'))
            peer.append(bytes.fromhex(json.loads(v['stdout'])['src/task.txt'][1]).decode().strip())
        yield state,int(beta),int(land[1]),int(land[2]!=land[3]),int(replay),*peer
if __name__=='__main__':
    print('state verify land moved replay ordinary_queue restored_queue')
    for row in ordinary(): print(*row)
