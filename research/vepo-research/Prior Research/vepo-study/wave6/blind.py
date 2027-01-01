from integrate import *
import random,shutil
pairs=[(k,c) for k in teams for c in 'ABCD']
random.Random(9199).shuffle(pairs)
key={}
for i,(team,c)in enumerate(pairs):
    name=f'r{i:02d}'
    key[name]=[team,c]
    d=base/'review'/name;d.mkdir(exist_ok=True)
    for f in files(c):
        p=base/'submissions'/who(team,c)/f
        if p.exists():shutil.copy(p,d/f)
save('key',key)
