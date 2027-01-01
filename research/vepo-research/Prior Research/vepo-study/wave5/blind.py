from integrate import *
import random,difflib
pairs=[(team,c) for team in teams for c in files]
random.Random(702).shuffle(pairs)
key={}
for j,(team,c) in enumerate(pairs):
    tag=f'entry{j:02d}'
    key[tag]=[team,c]
    patch=[]
    for f in paths(c):
        source=base/'base'/f
        old=source.read_text() if source.exists() else ''
        p=base/'code'/who(team,c)/f
        new=p.read_text() if p.exists() else old
        patch.extend(difflib.unified_diff(old.splitlines(True),new.splitlines(True),f,f))
    (base/'review'/(tag+'.diff')).write_text(''.join(patch))
save('key.json',key)
