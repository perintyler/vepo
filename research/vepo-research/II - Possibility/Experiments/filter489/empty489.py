from spelling_program import Graph,next_probe,bits
from pathlib import Path

class Decisions:
    def __init__(self,a,ts,M,post,W):
        self.catalog={}
        self.post=post
        self.W=W
        self.dag=Graph(type(W)())
        codes={}
        self.limit=0
        for n in range(max(ts)+1):
            a['firstword'].append(len(a['guard']))
            a['textbase'].append(len(a['text']))
            if n not in ts:continue
            t=ts[n]
            row=list(bits(t.optional|t.fixed))
            self.limit=max(self.limit,len(row))
            self.catalog[n]=row
            for k in row:
                w=t.words[k.bit_length()-1]
                assert len(w)==n
                a['text'].extend(w)
                c=0
                if k&t.optional:c=codes.setdefault(M[n].logic[k],len(codes)+1)
                a['guard'].append(c)
        a['firstword'].append(len(a['guard']))
        a['clause'].append(0)
        for neg,pos in codes:
            assert not neg&pos
            for b in bits(neg|pos):
                a['literal'].append(2*(b.bit_length()-1)+int(bool(b&pos)))
            a['clause'].append(len(a['literal']))
        assert self.limit<65536
    def bucket(self,a,n,m):
        if self.post:
            a['posting'].append(len(a['member']))
            a['member'].extend(j for j,k in enumerate(self.catalog[n]) if k&m)
    def build(self,t,d,r,f):
        self.W.charge('decisions',1)
        if not d:return 0
        if not r:return 1
        i=next_probe(t,d,r,f)
        assert f>>i&1
        row=tuple((b,self.build(t,p&d,p&r,f^(1<<i))) for b,p in sorted(t.columns[i].items()) if p&d and p&r)
        return self.dag.intern((i,row))
    def verify(self,t,d,r,f,q):
        self.W.charge('choice_verify',1)
        if not d:
            assert not q
            return
        if not r:
            assert q==1
            return
        j,arcs=self.dag.nodes[q]
        assert j==next_probe(t,d,r,f) and f>>j&1
        col=t.columns[j]
        nxt=dict(arcs)
        assert set(nxt)=={b for b,p in col.items() if p&d and p&r}
        for b,p in col.items():
            if d&p:self.verify(t,d&p,r&p,f^(1<<j),nxt.get(b,1))
    def finish(self,a):
        a.setdefault("nextid",[])
        a.setdefault("literal",[])
        if self.post:a['posting'].append(len(a['member']))
        for j,row in [(0,()),(0,())]+self.dag.nodes[2:]:
            a['pos'].append(j)
            a['offset'].append(len(a['testbyte']))
            for b,k in row:
                a['testbyte'].append(b)
                a['nextid'].append(k)
        a['offset'].append(len(a['testbyte']))
    def source(self):
        s=Path(__file__).with_name('filter489.h').read_text()
        return '#define LIMIT '+str(self.limit)+'\n#define POST '+str(int(self.post))+'\n'+s
