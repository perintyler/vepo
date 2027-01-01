from collections import defaultdict, Counter
from order_blocks import Work
from price_atlas import PriceAtlas, normalize, subtract
from migration_check import require

ZERO=(0,0,0)
def add(a,b):
    return tuple(i+j for i,j in zip(a,b,strict=True))

def pack(previous, choices, stride, work):
    out=defaultdict(int)
    bits=8*stride
    for (p,f),row in previous.items():
        x=int.from_bytes(row,'little')
        for (a,b,c),_ in choices:
            require(min(a,b,c)>=0)
            key=(p+a,f+c)
            size=len(row)+stride*b
            work.charge('shifts',1)
            if key not in out:work.charge('rows',1,2000000)
            before=out[key]
            width=max((before.bit_length()+bits-1)//bits*stride,size)
            work.charge('words',(width+7)//8)
            work.charge('bits',8*(width-(before.bit_length()+bits-1)//bits*stride),480000000)
            out[key]=before+(x<<(bits*b))
    return {k:x.to_bytes(((x.bit_length()+bits-1)//bits)*stride,'little') for k,x in out.items()}

class Fiber:
    def __init__(self,p,weights,passive=1):
        self.p=p
        self.work=Work()
        self.weights=weights
        self.passive=passive
        require(len(weights)==p.width and all(type(i) is int and i>=1 for i in weights))
        require(type(passive) is int and passive>=1)
        total=max(len(x) for n,x,t in p.data.values())
        self.total=1
        for step in p.steps:self.total*=len(step)
        self.stride=((total*self.total).bit_length()+7)//8
        self.tables=[{(0,0):(1).to_bytes(self.stride,'little')}]
        self.work.charge('bits',8*self.stride,480000000)
        for step in p.steps:self.tables.append(pack(self.tables[-1],step,self.stride,self.work))
    def at(self,t,target):
        self.work.charge('lookup',1)
        a,b,c=target
        if min(target)<0:return 0
        block=t.get((a,c),b'')
        return int.from_bytes(block[self.stride*b:self.stride*(b+1)],'little')
    def branches(self,origin,options,i):
        for delta,k in options:
            target=subtract(origin,delta)
            count=self.at(self.tables[i],target)
            if count:yield target,k,count
    def blocks(self,costs):
        shape,origin=normalize(set(costs))
        require(shape in self.p.data)
        for target,code,n in self.branches(origin,self.p.data[shape][1],-1):
            yield target,code,n*self.weights[code]*self.passive
    def count(self,costs):
        return sum(n for t,k,n in self.blocks(costs))
    def select(self,costs,index):
        require(type(index) is int and index>=0)
        for origin,code,n in self.blocks(costs):
            if index>=n:
                index-=n
                continue
            index,idle=divmod(index,self.passive)
            index,alias=divmod(index,self.weights[code])
            result=code
            for i in reversed(range(len(self.p.steps))):
                for target,k,mass in self.branches(origin,self.p.steps[i],i):
                    if index>=mass:
                        index-=mass
                        continue
                    result+=self.p.width*k
                    origin=target
                    break
                else:raise ValueError("no prefix")
            require(index==0 and origin==ZERO)
            return result,alias,idle
        raise ValueError("ordinal")
    def rank(self,costs,key,alias,idle):
        require(type(key) is int and 0<=key<self.p.width*self.total)
        mask,code=divmod(key,self.p.width)
        w=self.weights[code]
        require(type(alias) is int and 0<=alias<w and type(idle) is int and 0<=idle<self.passive)
        base=0
        for origin,c,n in self.blocks(costs):
            if c!=code:
                base+=n
                continue
            idx=0
            for i in reversed(range(len(self.p.steps))):
                step=self.p.steps[i]
                all_bits=max(k for d,k in step)
                for target,k,mass in self.branches(origin,step,i):
                    if (mask&all_bits)==k:
                        origin=target
                        break
                    idx+=mass
                else:raise ValueError("mask")
            require(origin==ZERO)
            return base+(idx*w+alias)*self.passive+idle
        raise ValueError("code")

    def histogram(self):
        layouts=defaultdict(list)
        for shape,(n,anchors,reachable) in self.p.data.items():
            w={self.weights[c] for _,c in anchors}
            require(len(w)==1)
            layouts[tuple(a for a,c in anchors),w.pop()].append(shape)
        hist=Counter()
        for (anchors,w),shapes in layouts.items():
            t=pack(self.tables[-1],[(a,None) for a in anchors],self.stride,self.work)
            reach=self.p.data[shapes[0]][2]
            assert reach.keys()==t.keys()
            best=(0,None)
            seen=mass=0
            for (a,c),row in t.items():
                self.work.charge('slots',len(row)//self.stride)
                n=0
                for i in range(0,len(row),self.stride):
                    x=int.from_bytes(row[i:i+self.stride],'little')
                    if not x:continue
                    n+=1
                    if w*x not in hist:self.work.charge('bins',1,500000)
                    hist[w*x]+=len(shapes)
                    mass+=x
                    if x>best[0]:best=(x,(a,i//self.stride,c))
                assert n==reach[a,c].bit_count()
                seen+=n
            assert seen==self.p.data[shapes[0]][0] and mass==self.total*len(anchors)
            costs={add(best[1],d) for d in shapes[0]}
            print('mode',len(shapes),w,seen,best[0]*w,self.p.rank(costs),sorted(costs))
            assert self.count(costs)==best[0]*w*self.passive
            del t
        return hist
