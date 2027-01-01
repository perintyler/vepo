from pathlib import Path
import sys
base=Path(__file__).resolve().parent.parent
sys.path.append(str(base/'reach79'))
from dynamic import *
from fractions import Fraction
def reverse(rows,w):
    low={i:0 for i in rows}
    high=low.copy()
    for n,table in rows.items():
        for values in table.values():
            l,h=values[0][1],0
            for y,s in values:l&=s;h|=s
            for t in bits(l):low[t]|=n
            for t in bits(h):high[t]|=n
    return closure(low,w),closure(high,w)
def partition(rows,ds,k,w,coarse=False):
    low,high=reverse(rows,w)
    classes=[]
    cheap=0
    bound=len(rows)+1
    freq=Counter()
    for p,d in enumerate(ds):
        if d==1:continue
        heavy=[]
        for n,parts in rows.items():
            if p not in parts or not coarse and all(y==parts[p][0] for y in parts[p]):continue
            freq[(low[n].bit_count(),high[n].bit_count())]+=1
            if low[n].bit_count()>k:
                heavy.append(parts[p])
                bound=min(bound,low[n].bit_count())
            
        by=defaultdict(list)
        for i in range(d.bit_count()):
            key=i if coarse and heavy else tuple(c[i][0] for c in heavy)
            by[key].append(i)
        for n,t in rows.items():
            if p not in t:continue
            if any(len({i if coarse else t[p][i][0] for i in block})>1 for block in by.values()):
                cheap|=high[n]
        classes.append(list(by.values()))
    return classes,cheap.bit_count(),bound,freq
def spectrum(classes):
    hist={1:1}
    for parts in classes:
        nxt=Counter()
        for a,x in hist.items():
            for b,y in Counter(map(len,parts)).items():nxt[a*b]+=x*y
        assert len(nxt)<=150000
        hist=nxt
    return hist
def summary(h):
    total=sum(x*y for x,y in h.items())
    assert total==2028876595200
    need=(9*total+9)//10
    count=0
    for x,y in sorted(h.items(),reverse=True):
        k=min(y,(need+x-1)//x)
        count+=k
        need-=k*x
        if need<=0:break
    assert -x<need<=0
    collision=Fraction(sum(x*x*y for x,y in h.items()),total**2)
    print('sizes',len(h),sum(h.values()),min(h),max(h),'mass90',count,'collision',collision,float(collision))
    def miss(n):
        return sum(x*y*math.exp(n*math.log1p(-x/total)) for x,y in h.items())/total
    lo,hi=0,total*10
    while lo+1<hi:
        m=(lo+hi)//2
        if miss(m)>.1:lo=m
        else:hi=m
    print('iid anchors expected90 approx',hi,miss(lo),miss(hi))
if __name__=='__main__':
    data=load(Path(sys.argv[1]))
    for fan in [1,10000]:
        names,rows=extract(data,fan)
        for coarse in [False,True]:
            w=Counter()
            classes,cheap,bound,freq=partition(rows,data[1],len(rows)//10,w,coarse)
            print(fan,coarse,cheap,bound,'weights',sum(freq.values()),w,'anchor',math.prod(len(c[0]) for c in classes))
            if cheap>len(rows)//10:
                print('failed',sorted(freq.items(),reverse=True)[:15])
                continue
            hist=spectrum(classes)
            summary(hist)
            Path(sys.argv[2],str(fan)+str(int(coarse))+'.json').write_text(json.dumps([classes,hist]))
