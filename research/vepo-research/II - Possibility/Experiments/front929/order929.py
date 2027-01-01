from probe928 import *
tags=['AS','BS']+[a+b for a in 'BDT' for b in 'IG']

def sequence(bits,local,tag,w):
    mode,exterior=tag
    ext=set().union(*(t for r,a,t in local))
    graph={i:set() for i in set(bits)|ext}
    for r,a,t in local:
        q=r|a|(t if exterior=='G' else set())
        w.charge('layout',len(q)**2)
        for i in q:graph[i]|=q-{i}
    def divide(todo):
        parts=[]
        while todo:
            s=todo.pop()
            q=[s]
            for i in q:
                w.charge('separator',1+len(graph[i]))
                extra=graph[i]&todo
                todo-=extra
                q.extend(extra)
            parts.append(set(q))
        return parts
    def go(block):
        if len(block)<=1:return sorted(block)
        def score(i):
            rest=divide(block-{i})
            balance=max(map(len,rest))
            degree=-len(graph[i]&block)
            touched=-len(graph[i]-block)
            return dict(B=(balance,degree,i),D=(degree,balance,i),T=(degree,touched,balance,i))[mode]
        p=min(block,key=score)
        parts=sorted(divide(block-{p}),key=lambda q:(len(q),min(q)))
        return [p]+[v for s in parts for v in go(s)]
    if mode=='A':return sorted(bits)+sorted(ext)
    if exterior=='G':return go(set(bits)|ext)
    seq=go(set(bits))
    if exterior=='S':return seq+sorted(ext)
    pos={v:j for j,v in enumerate(seq)}
    anchors=defaultdict(list)
    for v in sorted(ext):
        j=max(pos[i] for r,a,t in local if v in t for i in r|a)
        anchors[j].append(v)
    return [v for j,i in enumerate(seq) for v in [i]+anchors[j]]

class Front(Search):
    def __init__(self,bits,local,weights,cap,work,tag):
        self.series=[]
        self.work,self.cap=work,cap
        self.ids=sequence(bits,local,tag,work)
        self.pos={v:j for j,v in enumerate(self.ids)}
        self.cost=[weights[i] if i in bits else cap+1 for i in self.ids]
        size=len(self.ids)
        if size>256 or cap>64:raise OverflowError('scope')
        assert all(0<weights[i]<=cap for i in bits)
        self.nodes=[(size,0,0),(size,1,1)]
        self.pool={}
        self.memo={}
        self.legal=self.static(local)
        empty=self.cube({self.pos[i]:False for i in bits})
        assert self.apply('and',empty,self.legal)==empty
        self.layers=[self.close(self.legal,self.apply('diff',self.legal,empty))]

    def count(self,root):
        ways=[0,1]
        self.work.charge('sum',len(self.nodes))
        for j,x,y in self.nodes[2:]:
            ways.append(sum(ways[v]<<(self.nodes[v][0]-j-1) for v in (x,y)))
        return ways[root]<<self.nodes[root][0]

def run(bits,local,weights,cap,tag):
    w=Budget()
    w.charge('live',128)
    r=dict(tag=tag,work=w,phase='build')
    b=Front.__new__(Front)
    try:
        b.__init__(sorted(bits),local,weights,cap,w,tag)
        r.update(phase='cut',built=b.record(),reach=b.count(b.layers[0]))
        r['cuts']=list(b.exclusions())
        r['phase']='done'
    except OverflowError as e:r['error']=str(e)
    if hasattr(b,'legal'):
        r['legal']=b.count(b.legal)
        if r['phase']=='build':r['phase']='close'
    r.update(b.record())
    return r

def main():
    z,f=src('unix')
    w=Budget()
    a,b,k,g,rules,weights=prepare(z,f,w)
    for bits in components(weights,rules,w):
        if sum(weights[i] for i in bits)<=k:continue
        for side,local in enumerate(contexts(bits,rules,w)):
            answers={}
            for tag in tags:
                gc.collect()
                r=run(bits,local,weights,k,tag)
                print(json.dumps(dict(r,side=side,n=len(bits)),sort_keys=True),flush=True)
                for key in ['legal','reach']:
                    if key in r:assert answers.setdefault(key,r[key])==r[key]
if __name__=='__main__':main()
