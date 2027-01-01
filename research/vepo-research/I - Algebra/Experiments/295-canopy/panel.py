from source import TIP,paths
from canopy import forest,profile,size
from pooled import project,join
from twowave import policies
from collections import Counter
rows={}
for p in sorted(paths):rows.setdefault(p.split(b'/')[0],[]).append(p)
out=((0,0,0,0),)
for group in rows.values():
    t,=forest(group)
    if size(t)>17:continue
    assert project(profile(t,2))==tuple((p.worst,p.empty) for p in policies(group))
    out=join(out,profile(t,3))
    print(size(t),len(profile(t,3)),project(profile(t,3)))
print(TIP,len(out),project(out))
