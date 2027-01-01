from itertools import combinations,product
def _add(a,b,width):
    # Signed two's-complement masks, least significant plane first.
    carry=0
    out=[]
    for i in range(width):
        x=a[min(i,len(a)-1)]
        y=b[min(i,len(b)-1)]
        xy=x^y
        out.append(xy^carry)
        carry=(x&y)|(xy&carry)
    return out

def _clip(a,w,full):
    # Clamp to signed w-bit range.
    overflow=0
    sign=a[-1]
    for x in a[w-1:-1]:
        overflow|=x^sign
    keep=full^overflow
    low=overflow&(full^sign)
    return [(x&keep)|low for x in a[:w-1]]+[sign]

def signs(events,full):
    """Return strictly positive running totals on each independent lane."""
    if not events:return []
    h=(len(events)-1).bit_length()
    rows=[[[pos|neg,neg] for pos,neg in events]]
    rows[0].extend([[0,0]]*((1<<h)-len(events)))
    for level in range(1,h+1):
        old=rows[-1]
        rows.append([_add(old[i],old[i+1],level+2) for i in range(0,len(old),2)])
    offsets=[[0]*(h+3)]
    for level in range(h,0,-1):
        later=[]
        for i,p in enumerate(offsets):
            later.append(_clip(p,level+2,full))
            total=_add(p,rows[level-1][2*i],level+4)
            later.append(_clip(total,level+2,full))
        offsets=later
    result=[]
    for p,u in zip(offsets,rows[0]):
        a,b,c,sign=_add(p,u,4)
        result.append((a|b|c)&(full^sign))
    return result[:len(events)]

def decode(n,edges,answers,D,full):
    # Fixed identifying graph, one lane per label.
    incident=[[] for _ in range(n)]
    for (a,b),x in zip(edges,answers):
        incident[a].append((b,x))
        incident[b].append((a,x))
    steps=[[] for _ in range(n+1)]
    for v,row in enumerate(incident):
        if len(row)<=D:continue
        by_side=[]
        for base in (0,full):
            masks=[x^base for _,x in row]
            seq=[(x,0) for x in masks]+[(0,full)]*D
            seq.extend((x^full,x) for x in masks)
            by_side.append(signs(seq,full)[len(row)+D-1:])
        j=0
        cuts=sorted({1,n,v+1}|{u+1 for u,x in row})
        for left,right in zip(cuts,cuts[1:]):
            while j<len(row) and row[j][0]<left:j+=1
            bad=by_side[int(left>v)][j]
            steps[left].append((bad,0))
            steps[right].append((0,bad))
    allsteps=[]
    positions=[]
    for a in range(1,n):
        allsteps.extend(steps[a])
        positions.append(len(allsteps))
    blocks=[0]+signs(allsteps,full)
    candidates=[full^blocks[j] for j in positions]
    values=[0]
    for mask in candidates:
        if mask&values[-1]:return None
        values.append(mask|values[-1])
    if values[-1]!=full:return None
    if any(sum(x!=(values[u]^values[v]) for u,x in row)>D
           for v,row in enumerate(incident)):return None
    return tuple(candidates)
units=2*sum(3**k*k for k in [1,5,8])+16*3*128+611*(16*7+8*112)+10000
assert units<=800000,units
for k in (1,5,8):
    seq=list(product((-1,0,1),repeat=k))
    full=(1<<len(seq))-1
    def pack(values):return sum(int(x)<<i for i,x in enumerate(values))
    got=signs([(pack(x[j]==1 for x in seq),pack(x[j]==-1 for x in seq)) for j in range(k)],full)
    assert got==[pack(sum(x[:j+1])>0 for x in seq) for j in range(k)]
print("sign paths",3+243+6561)
for k in (15,16,17,31,32,33,63,64,65):
    x=([1]*k+[-1]*(k+2))*3
    got=signs([(int(t==1),int(t==-1)) for t in x],1)
    s=0
    for j,val in enumerate(x):
        s+=val
        assert got[j]==int(s>0)
edges=list(combinations(range(4),2))+[(2,4)]
def trial(bits,words):
    cuts=list(product(range(1,5),repeat=bits))
    truths=[tuple(sum((a<g<=b)<<j for j,g in enumerate(c)) for a,b in edges) for c in cuts]
    yes=0
    for obs in words:
        candidates=[]
        for c,t in zip(cuts,truths):
            bad=set()
            for e,x,y in zip(edges,obs,t):
                if x!=y:
                    if bad.intersection(e):break
                    bad.update(e)
            else:candidates.append(tuple(sum((g==i)<<j for j,g in enumerate(c)) for i in range(1,5)))
        assert len(candidates)<=1
        actual=decode(5,edges,obs,1,(1<<bits)-1)
        assert actual==(candidates[0] if candidates else None)
        yes+=actual is not None
    print(bits,yes)
trial(1,product(range(2),repeat=7))
trial(2,([int((i*1009)%16384>>(2*j))&3 for j in range(7)] for i in range(480)))
# Clean 00111 and 00011 with errors at 01 and 02 share one endpoint.
y=[0,0,1,3,3]
obs=[y[a]^y[b] for a,b in edges]
obs[0]^=1
obs[1]^=2
assert decode(5,edges,obs,1,3) is None
for bit in (0,1):
    assert decode(5,edges,[(x>>bit)&1 for x in obs],1,1)
print("units",units)
