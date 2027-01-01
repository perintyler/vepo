from functools import cache
units=0
def tick():
    global units
    units+=1
    if units>690000:raise RuntimeError(units)
def split(s):
    return tuple(t.strip('0') for t in s.split('000') if t.strip('0'))
def acts(s):
    n=len(s)
    for i in range(1,n+1):
        v=[j for j in (i-3,i-1,i) if 0<=j<n and s[j]!='0']
        if len(v)>1:yield i,v
def lower(s):
    d=[0]*4
    for x in s:d.append(max(d[-1],d[-4]+int(x)))
    return d[-1]
def nexts(s,v):
    a=list(s)
    for j in v:a[j]='0'
    for j in v:
        a[j]=str(int(s[j])-1)
        yield split(''.join(a))
        a[j]='0'
@cache
def exact(s):
    if len(s)==1:return int(s),-1
    bound=lower(s)
    best=1000,-1
    for i,v in sorted(acts(s),key=lambda z:(-len(z[1]),min(z[0]-1,len(s)-z[0]))):
        vals=[]
        for parts in nexts(s,v):
            tick()
            if 1+sum(lower(t) for t in parts)>=best[0]:break
            value=1+sum(exact(t)[0] for t in parts)
            if value>=best[0]:break
            vals.append(value)
        else:
            best=max(vals),i
            if best[0]==bound:break
    return best
if __name__=='__main__':
    for length in range(1,32):
        print(length+3,exact('3'*length),units,exact.cache_info().currsize,flush=True)
        if units>130000:break
