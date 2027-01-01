from match import *
import random
names,ds,boxes=json.loads(Path('events.json').read_bytes())
w=Counter()
def basic():
    out=[]
    for b in sorted(boxes,key=lambda q:(math.prod(x.bit_count() for x in q),q)):
        for j,row in enumerate(out):
            w['attempts']+=1
            if all(a&c for a,c in zip(row,b)):
                out[j]=[a&c for a,c in zip(row,b)]
                break
        else:out.append(b)
    return [[(v&-v).bit_length()-1 for v in s] for s in out]
def left(suite):
    lookup=[[0]*x.bit_count() for x in ds]
    for i,z in enumerate(suite):
        for j,x in enumerate(z):lookup[j][x]|=1<<i
    misses=Counter()
    for b in boxes:
        ok=(1<<len(suite))-1
        for d,s,t in zip(ds,b,lookup):
            if d==s:continue
            ok&=sum(t[x.bit_length()-1] for x in bits(s))
        if not ok:misses[sum(x!=y for x,y in zip(b,ds))]+=1
    return misses
greedy=basic()
assert not left(greedy)
print('greedy',len(greedy),w)
assert w['attempts']*16<60000000
rng=random.Random(7801)
print('random',left([[rng.randrange(d.bit_count()) for d in ds] for i in range(2016)]))
print('single edits',left([[0]*j+[x]+[0]*(len(ds)-1-j) for j,d in enumerate(ds) for x in range(1,d.bit_count())]+[[0]*len(ds)]))
