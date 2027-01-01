from pkg800 import *
def baseline(seq,w):
    heap=[(k.bit_length(),(k,),k) for k in seq]
    heapify(heap)
    total=0
    while len(heap)>1:
        _,x,a=heappop(heap)
        _,y,b=heappop(heap)
        z=convolve(a,b,w)
        total+=toll(a,b,z,w)
        heappush(heap,(z.bit_length(),x+y,z))
    return total
for line in (Path(__file__).parent.parent/'types799/scope.log').read_text().splitlines():
    if ' all ' not in line:continue
    if line.startswith('input '):
        tag,v=line.split(" all ")
        name=tag[6:]
        n,k,d,r=v.split(' ',3)
        seq=ast.literal_eval(r)
        w=Budget()
        try:
            score,operations,parts=split(seq,w)
            greedy=baseline(seq,w)
            assert score<=greedy
        except OverflowError as e:
            print('unknown',name,str(e),dict(w))
            score=None
            continue
        size=prod(range(1,2*len(seq)-2,2))
        assert size.bit_length()<=8192
        print('case',name,n,len(str(size)),score,greedy,w['partitions'],w['batches'],len(parts),dict(w))
        print('plan',name,size,operations,parts)
    elif line.startswith("opt ") and score is not None:
        count,best,ways,t,g,s=map(int,line.split(" all ")[1].split())
        if count>1:
            assert score==best and t==size and greedy==g
            print('dp',name)
