from pathlib import Path
from collections import Counter,defaultdict
import re,ast
def parse(file):
 for line in Path(file).read_text().splitlines():
    if 'index20 ' not in line:continue
    label=line.split('index20 ')[1].split()[0]
    n=Counter({k:int(v) for k,v in re.findall(r'\b(\w+)(?:=|: )(\d+)',line)})
    sweep,forced,alone=ast.literal_eval(line.split('rivals=')[1].split(' result=')[0])
    n.update(sweep=sweep[0],forced=forced[0],setup=forced[1],pairs=forced[2],solo=alone[0],sologuards=alone[2],built=int(n['indexed_bytes']!=0),groups=1)
    if 'Some((' in line:
        (full,direct,hits),(setup,ram,windows,probes)=ast.literal_eval(line.split('controls=Some(')[1].split(') rivals=')[0])
        assert hits==n['admitted']
        n.update(full=full,direct=direct,planes=setup,ram=ram,windows=windows,words=probes)
    assert n['shifted']+n['implied']==n['sweep']
    yield label,n
groups=defaultdict(Counter)
for label,n in parse('installeda.log'):
    for key in ['all',label.split('/')[-1]]:groups[key].update(n)
    print(label,n['count'],n['admitted'],n['sweep'],n['indexed_bytes'])
print('empty',Path('installeda.log').read_text().count('empty20 '))
for key,n in groups.items():print(key,dict(n))
for key,n in parse('checka.log'):print(key,dict(n))
