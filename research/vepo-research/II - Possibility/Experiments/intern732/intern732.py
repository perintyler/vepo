from cut731 import *
from probe722 import Prop
from array import array

class Compact(Engine):
    def __init__(self,w):
        super().__init__(w)
        self.index={}
        self.prefix=None
    def key(self,rows):
        w=self.w
        w.charge('read',len(rows))
        indexes=[]
        for c in rows:
            if c not in self.index:
                w.charge("words",len(c)+1,2000000)
                self.index[c]=len(self.index)
            indexes.append(self.index[c])
        size=max(indexes)//8+1
        if size>2*len(indexes):
            return b'S'+array('I',sorted(indexes)).tobytes()
        buf=bytearray(size)
        for i in indexes:buf[i//8]|=1<<(i%8)
        return b'B'+bytes(buf)
    def visit(self,rows,depth):
        if not rows:return 1
        key=self.key(rows)
        if key not in self.memo:
            if not len(self.memo)%128:guard()
            self.w.charge("naive",sum(len(c)+1 for c in rows))
            self.w.charge("words",(len(key)+7)//8,2000000)
            if not self.prefix and self.w['naive']>=2000000:self.prefix=(self.w['words'],len(self.index))
            self.w.charge("states",1,150000)
            parts=list(components(rows,self.w))
            if len(parts)>1:
                r=1
                for c in parts:
                    r*=self.visit(c,depth)
                    if not r:break
            else:
                freq=Counter(abs(t) for c in rows for t in c)
                V={i for i in freq if i>TRUE}
                if V:
                    bonus=Counter()
                    for c in rows:
                        if len(c)!=2:continue
                        i,j=sorted(map(abs,c))
                        if i<TRUE<j:bonus[j]+=freq[i]
                    v=min(V,key=lambda i:(-freq[i]-bonus[i],i))
                    r=sum(self.run(V,rows,{t},depth+1) for t in [v,-v])
                else:
                    i=min(freq,key=lambda i:(-freq[i],i))
                    r=int(any(self.run(V,rows,{t},depth+1) for t in [i,-i]))
            self.memo[key]=r
        return self.memo[key]


def eval_count(s,ix,probe=True):
    if s is None:return 0
    V,rows,_=s
    if probe:
        extra=Prop(rows,ix.w).probe()
        if extra is None:return 0
        units={r for r in extra if len(r)==1}
        tail=simplify_units(set(rows)|units,ix.w)
        if tail is None:return 0
        fixed,rows=tail
        V=V-set(map(abs,fixed))
        rows=Prop(rows,ix.w).simplify()
    return ix.run(V,rows)
def solve(args,w):return eval_count(assemble(args,w),Compact(w))
def run(key,args,probe=True):
    gc.collect()
    w=Work()
    ix=Compact(w)
    try:
        n=eval_count(assemble(args,w),ix,probe)
        assert n>0
        prev=Path(__file__).parent.parent
        for l in (prev/'moments729/scope.log').read_text().splitlines():
            if l.startswith('ok '+str(key)+' '):assert n==ast.literal_eval(l[l.rindex('('):])[0]
        print('ok',probe,key,ix.prefix,dict(w),n)
    except (OverflowError,RecursionError) as e:
        print("unknown",probe,key,ix.prefix,str(e),dict(w))
if __name__=='__main__':
    from scope719 import cases
    for key,args in cases():
        if key=='double':run(key,args,False)
        run(key,args)
