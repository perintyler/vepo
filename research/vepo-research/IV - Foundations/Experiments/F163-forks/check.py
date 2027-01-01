from itertools import product
units=0
def tick(count):
    global units
    units+=count
    assert units<=535000
parents=(-1,0,1,2,3,1,5,6)
cost=(1,2,1,1,1,1,1,1)
def tabulate(labels):
    tick(8)
    peaks=[]
    price=0
    for i,x in enumerate(labels):
        v=peaks[parents[i]] if i else 0
        price+=cost[i]*(1+(v>=x))
        peaks.append(max(v,x))
    return price
print('static',min((tabulate(v),v) for v in product((1,2,3),repeat=8)))
def run(bits):
    seen={}
    def batch(req):
        tick(1)
        assert len(set(req))==len(req) and not seen.keys()&set(req)
        for i,x in req:seen[i,x]=bits[2*i+x-1 if i else 0]
        return sum(cost[i] for i,x in req)
    assert batch([(0,0),(2,0),(5,1)])==3
    assert batch([(1,seen[0,0]),(3,seen[2,0]),(6,seen[5,1])])==4
    p=seen[1,seen[0,0]]
    good=2+3*p
    bad=7-good
    assert batch([(good+2,seen[good+1,seen[good,p]]),(bad,p),
                  (bad+1,1-seen[bad,1-p]),(bad+2,0),(bad+2,1)])==5
    tick(1)
    got=[]
    for i,j in enumerate(parents):
        x=got[j] if i else 0
        got.append(seen[i,x])
        assert got[i]==bits[2*i+x-1 if i else 0]
for b in product((0,1),repeat=15):run(b)
print('all 32768 inputs OK',units)
