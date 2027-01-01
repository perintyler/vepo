from powers817 import Direct
from tails816 import *
from factored_spectrum import FactoredSpectrum
from migration_check import require

def bits(mask):
    while mask:
        bit=mask&-mask
        yield bit.bit_length()-1
        mask-=bit

def supports(z,w):
    order,_=reachable(z,z.root,w)
    dom={0:1}
    for p in order:
        op,x,y=z.nodes[p]
        if op=='power':
            w.charge("stride",len(x)+1)
            if y*len(x)>=8192:raise OverflowError("support span")
            m=sum(1<<(i*y) for i in range(len(x)+1)) if y else 1
        elif op=='add':m=(dom[x.proof]<<x.shift)|(dom[y.proof]<<y.shift)
        else:
            a,b=dom[x.proof],dom[y.proof]
            if a.bit_count()>b.bit_count():a,b=b,a
            if a==1:m=b
            elif a&(a+1)==0 and b&(b+1)==0:
                m=(1<<(a.bit_length()+b.bit_length()-1))-1
            else:
                w.charge('shift',a.bit_count())
                m=0
                for i in bits(a):m|=b<<i
        w.charge('support_words',(m.bit_length()+63)//64)
        dom[p]=bounded(m)
    return dom

def block(left,right,mirror,d,w):
    w.charge('intersect',1)
    n=right.bit_length()-1
    allowed=left&(mirror>>(n-d) if n>=d else mirror<<(d-n))
    w.charge('block',allowed.bit_count())
    return bits(allowed)

def select_power(labels,step,d,rank,price,w):
    items=sorted((price(b)-price(a),a,b) for a,b in labels)
    w.charge('price_sort',len(items)*len(items).bit_length())
    mask=0
    if step:
        take=d//step
        require(0<=take<=len(items) and take*step==d)
        if take==0:
            require(rank==0)
            for _,a,b in items:mask|=a
            return mask
        limit=items[take-1][0]
        fixed=sum(v<limit for v,a,b in items)
        needed=take-fixed
    else:
        require(d==0)
        limit=0
    left=sum(v==limit for v,a,b in items)
    count=comb(left,needed) if step else 1<<left
    require(0<=rank<count)
    for v,a,b in items:
        if v!=limit:mask|=b if v<limit else a
        else:
            low=count*(left-needed)//left if step else count//2
            if rank<low:
                count=low
                mask|=a
            else:
                rank-=low
                count-=low
                if step:needed-=1
                mask|=b
            left-=1
    require(count==1 and rank==0)
    return mask
class Optima:
    def __init__(self,z,w,A=1,B=1):
        require(B>0)
        self.z=z
        self.scores,self.known=compile_face(z,w,A,B)
        self.dom=supports(z,w)
        self.rev={p:int(format(mask,'b')[::-1],2) for p,mask in self.dom.items()}
        self.memo={}
        off,self.price=prices(z,w)
        self.bias=off+self.price(z.root.bits)
        self.A=A;self.B=B
        self.layers={d+z.root.shift:move(self.visit(z.root.proof,d,0,w),self.bias)
                     for d in bits(self.dom[z.root.proof])}
    def supported(self,e,d):
        return e.shift<=d and (self.dom[e.proof]>>(d-e.shift))&1
    def blocks(self,x,y,d,w):
        return block(self.dom[x.proof],self.dom[y.proof],self.rev[y.proof],d,w)
    def visit(self,p,d,depth,w):
        if depth>300:raise OverflowError("tail depth")
        w.charge("demand",1)
        if d in self.known.get(p,{}):
            k=self.A*d-self.scores[p]
            require(k%self.B==0)
            return k//self.B,self.known[p][d]
        if p in self.memo and d in self.memo[p]:return self.memo[p][d]
        w.charge("memo",1,2000000)
        op,x,y=self.z.nodes[p]
        if op=='power':
            w.charge('power_rows',1+len(x),2000000)
            row=choose(x,y,range(0,len(x)*y+1,y or 1),self.price,w)
            self.memo[p]={i:(v,n) for i,(v,n,m) in row.items()}
            return self.memo[p][d]
        best=None
        if op=='add':
            for e in (x,y):
                if self.supported(e,d):
                    w.charge('extra',1)
                    best=meet(best,move(self.visit(e.proof,d-e.shift,depth+1,w),self.price(e.bits)))
        else:
            for k in self.blocks(x,y,d,w):
                best=meet(best,join(self.visit(x.proof,k,depth+1,w),self.visit(y.proof,d-k,depth+1,w)))
        require(best is not None)
        self.memo.setdefault(p,{})[d]=best
        return best
    def select(self,distance,rank,w):
        require(type(distance) is int and distance in self.layers)
        need,total=self.layers[distance]
        require(type(rank) is int and 0<=rank<total)
        root=self.z.root
        todo=[(root.proof,distance-root.shift,rank)]
        mask=root.bits
        def cell(p,d,face):
            if face and d not in self.known.get(p,{}):return None
            return self.visit(p,d,0,w)
        while todo:
            w.charge("recovery",1)
            p,d,r=todo.pop()
            val,n=self.visit(p,d,0,w)
            require(0<=r<n)
            if not p:continue
            onface=d in self.known.get(p,{})
            op,x,y=self.z.nodes[p]
            if op=='power':
                mask|=select_power(x,y,d,r,self.price,w)
            elif op=='add':
                for e in (x,y):
                    if not self.supported(e,d):continue
                    choice=cell(e.proof,d-e.shift,onface)
                    if not choice or choice[0]+self.price(e.bits)!=val:continue
                    if r<choice[1]:
                        mask|=e.bits
                        todo.append((e.proof,d-e.shift,r))
                        break
                    r-=choice[1]
                else:raise ValueError("failed sum")
            else:
                for k in self.blocks(x,y,d,w):
                    a=cell(x.proof,k,onface)
                    b=cell(y.proof,d-k,onface)
                    if not a or not b or a[0]+b[0]!=val:continue
                    if r<a[1]*b[1]:
                        l,t=divmod(r,b[1])
                        todo.extend([(x.proof,k,l),(y.proof,d-k,t)])
                        break
                    r-=a[1]*b[1]
                else:raise ValueError("failed product")
        changes=FactoredSpectrum.expand(self.z,mask)
        require(len(changes)==need)
        return changes
