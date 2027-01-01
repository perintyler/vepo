from route_saturation import Saturation
from route_components import reachable
from peel926 import *
from tests927 import subsets
from random import Random

class Probe(Saturation):
    def record(self):
        return dict(nodes=len(self.nodes),memo=len(self.memo),by=Counter(key[0] for key in self.memo))
    def close(self,legal,unseeded):
        n=self.work['close']
        if not n%500:self.series.append([n,len(self.memo)])
        return super().close(legal,unseeded)

class Bound(Probe):
    def remove(self,x,y,budget):
        self.work.charge('remove',1)
        if not x or x==y or y==1:return 0
        if not y:return x
        interval='interval',x,y
        same,empty=self.memo.get(interval,(-1,self.cap+1))
        if budget<=same:
            self.work.charge('same',1)
            return x
        if budget>=empty:
            self.work.charge('empty',1)
            return 0
        if not budget:return self.apply('diff',x,y)
        key='rm',x,y,budget
        if key in self.memo:return self.memo[key]
        i,a,b,c,d=self.split(x,y)
        low=self.remove(a,c,budget)
        high=self.remove(b,d,budget)
        if self.cost[i]<=budget:high=self.remove(high,c,budget-self.cost[i])
        out=self.node(i,low,high)
        if out in (x,0):
            pair=(budget,empty) if out else (same,budget)
            assert pair[0]<pair[1]
            if interval in self.memo:self.memo[interval]=pair
            else:self.save(interval,pair)
        else:self.save(key,out)
        return out

class Search(Bound):
    def intersects(self,root,values):
        dead=set()
        def walk(v):
            self.work.charge('walk',1)
            if v<2:return bool(v)
            if v in dead:return False
            i,a,b=self.nodes[v]
            if (walk((a,b)[values[i]]) if i in values else walk(a) or walk(b)):return True
            if len(dead)+len(self.memo)>=500000:raise OverflowError('visit memo')
            dead.add(v)
            return False
        return walk(root)
    def exclusions(self):
        good=self.layers[-1]
        bad=self.apply('diff',self.legal,good)
        remaining=self.legal
        while bad:
            values={}
            root=bad
            while root>=2:
                i,low,high=self.nodes[root]
                values[i]=not low
                root=low or high
            for i in list(values):
                bit=values.pop(i)
                if self.intersects(good,values):values[i]=bit
            self.work.charge('exclusion',len(values)+1,2000000)
            cube=self.cube(values)
            bad=self.apply('diff',bad,cube)
            remaining=self.apply('diff',remaining,cube)
            yield tuple(-self.ids[j] if v else self.ids[j] for j,v in sorted(values.items()))
        assert remaining==good

def make(cls,*args):
    obj=cls.__new__(cls)
    obj.series=[]
    obj.__init__(*args)
    return obj

def real(cls,bits,local,weights,cap):
    w=Budget()
    w.charge('live',128)
    obj=cls.__new__(cls)
    r=dict(method=cls.__name__,work=w,cuts=[],series=[],phase='saturate')
    obj.series=r['series']
    try:
        obj.__init__(sorted(bits),local,weights,cap,w)
        r.update(built=obj.record(),phase='cuts')
        for c in obj.exclusions():r['cuts'].append(c)
        r['phase']='done'
    except OverflowError as exc:r['error']=str(exc)
    r.update(obj.record())
    return r

def main():
    z,f=src('unix')
    w=Budget()
    a,b,k,g,rules,weights=prepare(z,f,w)
    for bits in components(weights,rules,w):
        if sum(weights[i] for i in bits)<=k:continue
        for side,local in enumerate(contexts(bits,rules,w)):
            answers=[]
            for cls in [Probe,Bound,Search]:
                gc.collect()
                r=real(cls,bits,local,weights,k)
                print(json.dumps(dict(r,side=side,n=len(bits)),sort_keys=True),flush=True)
                for prior in answers:
                    l=min(len(prior),len(r['cuts']))
                    assert prior[:l]==r['cuts'][:l]
                answers.append(r['cuts'])
if __name__=='__main__':main()
