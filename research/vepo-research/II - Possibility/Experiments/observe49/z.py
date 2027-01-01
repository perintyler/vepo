from collections import Counter
import sys
sys.setrecursionlimit(4000)

def postorder(root):
    seq=[]
    support={}
    todo=[(root,False)]
    while todo:
        x,back=todo.pop()
        if x in support: continue
        if not x.op: support[x]=x.mask
        elif back: support[x]=support[x.left]|support[x.right]
        else:
            todo.extend([(x,True),(x.right,False),(x.left,False)])
            continue
        seq.append(x)
    return seq,support

def plus(a,c):
    if a is not None: return (a[0],a[1]+c)

class Z:
    def __init__(self,work,cap=60000):
        self.work=work
        self.cap=cap
        self.nodes=[(0,None,None)]
        self.unique={}
        self.cache={}
    def node(self,b,left,right):
        if right is None: return left
        c=min(left[1],right[1]) if left is not None else right[1]
        k=b,plus(left,-c),plus(right,-c)
        if k not in self.unique:
            if len(self.nodes)>=self.cap: raise OverflowError('node cap')
            self.unique[k]=len(self.nodes)
            self.nodes.append(k)
        return self.unique[k],c
    def leaf(self,x):
        ans=(0,0)
        while x:
            b=x&-x
            ans=self.node(b,None,ans)
            x-=b
        return ans
    def combine(self,a,b,times,level=0):
        self.work['ops']+=1
        if level>=1500 or self.work['ops']>2000000: raise OverflowError(self.work)
        if a is None or b is None:
            return None if times else (a or b)
        if times:
            if not a[0]: return plus(b,a[1])
            if not b[0]: return plus(a,b[1])
            d=a[1]+b[1]
            a,b=(a[0],0),(b[0],0)
        else:
            if a[0]==b[0]: return a if a[1]<b[1] else b
            d=min(a[1],b[1])
            a,b=plus(a,-d),plus(b,-d)
        i,l,h=self.nodes[a[0]]
        j,_,_=self.nodes[b[0]]
        if i<j:
            a,b=b,a
            i,j=j,i
            _,l,h=self.nodes[a[0]]
        key=(times,a,b)
        if key not in self.cache:
            if times:
                assert i!=j
                x=self.combine(l,b,True,level+1)
                y=self.combine(h,b,True,level+1)
            else:
                if i==j:
                    _,lo,hi=self.nodes[b[0]]
                    lo,hi=plus(lo,b[1]),plus(hi,b[1])
                else: lo,hi=b,None
                x=self.combine(plus(l,a[1]),lo,False,level+1)
                y=self.combine(plus(h,a[1]),hi,False,level+1)
            value=self.node(i,x,y)
            if len(self.cache)>=160000: raise OverflowError('cache')
            self.cache[key]=value
        return plus(self.cache[key],d)

    def project(self,post,mask):
        seq,support=post
        if mask.bit_count()>999: raise OverflowError('width')
        values={}
        for x in seq:
            self.work['visited']+=1
            if self.work['visited']>2000000: raise OverflowError(self.work)
            if not support[x]&mask: values[x]=(0,0)
            elif not x.op: values[x]=self.leaf(x.mask&mask)
            elif x.op==1:
                assert not (support[x.left]&support[x.right])
                values[x]=self.combine(values[x.left],values[x.right],True)
            else:
                m=min(x.poly)
                values[x]=self.combine(plus(values[x.left],min(x.left.poly)-m),
                                       plus(values[x.right],min(x.right.poly)-m),False)
        root=values[seq[-1]]
        assert root[1]==0
        self.work['node_sum']+=len(self.nodes)
        self.work['peak']=max(self.work['peak'],len(self.nodes))
        self.work['cache_peak']=max(self.work['cache_peak'],len(self.cache))
        return root[0]

    def spectrum(self,root,delta,cap=32):
        # count, signed byte increment sum, OR, AND
        seen={0:(1,{0:(1,0,0,0)})}
        def visit(k,depth=0):
            if depth>=1500: raise OverflowError
            if k in seen: return seen[k]
            b,l,h=self.nodes[k]
            d={}
            total=0
            for bit,e in [(0,l),(b,h)]:
                if e is None: continue
                count,rows=visit(e[0],depth+1)
                total+=count
                for cost,(n,y,u,v) in rows.items():
                    s=cost+e[1]
                    if s>cap: continue
                    self.work['adds']+=1
                    if self.work['adds']>2000000: raise OverflowError(self.work)
                    old,size,anybit,allbit=d.get(s,(0,0,0,-1))
                    d[s]=(old+n,size+y+n*delta.get(bit,0),anybit|u|bit,allbit&(v|bit))
            seen[k]=total,d
            return seen[k]
        ans=visit(root)
        self.work['reachable']+=len(seen)
        return ans,seen
    def read(self,k,tables,cost,rank):
        mask=0
        while k:
            b,l,h=self.nodes[k]
            for bit,e in [(0,l),(b,h)]:
                if e is None: continue
                d=cost-e[1]
                amount=tables[e[0]][1].get(d,(0,))[0]
                if rank<amount:
                    k,cost,mask=e[0],d,mask|bit
                    break
                rank-=amount
            else: raise ValueError
        assert cost==rank==0
        return mask
