from forest import *
from contexts import frozen
class Packed:
    def __init__(self):
        self.entries={}
    def __iter__(self): return iter(self.entries.values())
    def __len__(self): return len(self.entries)

class HashBudget(Budget):
    def add(self,out,t,p):
        row=out.setdefault((t,len(p.w)),Packed())
        key=p.w,p.a
        if key not in row.entries:
            self.charge('saved')
            row.entries[key]=p
        elif row.entries[key].s<p.s: row.entries[key]=p
        self.peak=max(self.peak,len(row))

f,g,off=frozen()
b=HashBudget('hash')
try:
    profile=forest(g,f,off,b)
    print(sum(map(len,profile.values())),choose(profile,7619,b)[0])
except OverflowError as e: print('abstain',e)
print(b)
