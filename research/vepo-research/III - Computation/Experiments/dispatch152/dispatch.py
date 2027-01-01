from dataclasses import dataclass
from hashlib import sha256
import json,zlib
def wire(x):return (json.dumps(x,separators=(',',':'),sort_keys=True)+'\n').encode()
def path(x,h):return '/'.join('ab'[int(c)] for c in format(x,f'0{h}b'))+'/leaf.go'
def missing(k):
    return f'direct view error: I/O error: missing Git object {k}: An object with id {k} could not be found'
def extract(x,mask,h):
    n=1<<(h-1).bit_length()
    full=(1<<n)-1
    x&=mask
    holes=(~mask<<1)&full
    step=1
    while step<n:
        odd=holes
        d=1
        while d<n:
            odd^=(odd<<d)&full
            d*=2
        move=mask&odd
        mask=(mask^move)|(move>>step)
        x=(x&~move)|((x&move)>>step)
        holes&=~odd
        step*=2
    return x
def compare(h,A,B,terminal):
    full=(1<<h)-1
    x,y=A
    u,v=B
    fail0=x|u;fail1=y|v
    d0=x^u;d1=y^v
    barrier=fail0&fail1
    lead=1<<(barrier.bit_length()-1) if barrier else 0
    live=full&(-lead if lead else full)
    marked=(fail0|fail1)&live
    tail=int(not lead and terminal)
    count=(extract(d0,marked,h)+extract(d1,marked,h)+tail)<<(h-marked.bit_count())
    forced=(d0|(d1&fail0))&live
    if forced:k=1<<(forced.bit_length()-1)
    elif tail:return count,fail0
    else:
        possible=d1&live
        k=possible&-possible
    if not k:return count,None
    return count,(fail0&(-2*k))|(0 if d0&k else k)
@dataclass
class Index:
    pin:str
    planes:tuple
    root:object
    gates:dict
    terminal:object
    h:int
    def lookup(self,x):
        assert 0<=x<1<<self.h
        if self.root:return self.root
        v=(~x&self.planes[0])|(x&self.planes[1])
        if not v:return self.terminal
        i=v.bit_length()-1
        return self.gates[str(2*i+((x>>i)&1))]
    def report(self,order):
        files=[]
        out=dict(delta_id=self.pin,draft=None)
        for x in order:
            label=self.lookup(x)
            if type(label)==str:
                out.update(status='unavailable',error=label)
                break
            files.append(dict(label,path=path(x,self.h)))
        else:out.update(status='parse_error' if any(f['issue'] for f in files) else 'clean',files=files)
        return dict(tool='tree-sitter',results=[out])
    def changed(self,other):
        assert self.h==other.h
        if self.pin!=other.pin or self.root!=other.root:return 1<<self.h,0
        if self.root:return 0,None
        for key in self.gates.keys()&other.gates.keys():assert self.gates[key]==other.gates[key]
        return compare(self.h,self.planes,other.planes,self.terminal!=other.terminal)
def compile_index(meta,tape):
    pin,base,tree,blob,digest,layers=meta
    status={}
    terminal=None
    h=len(layers)
    for entry in tape:
        p=entry['path']
        word=p.split('/')[:-1]
        assert len(word)==h and all(c in ('a','b') for c in word) and p.endswith('/leaf.go')
        report=entry['answer']['report']
        o,=report['results']
        assert o['delta_id']==pin and o['draft'] is None and report['tool']=='tree-sitter'
        error=o.get('error')
        keys=[base,tree]+[pair['ab'.index(c)] for c,pair in zip(word,layers)]+[blob]
        for key in keys:
            stop=error if error==missing(key) else None
            assert status.setdefault(key,stop)==stop
            if stop:break
        else:
            assert not error
            f,=o['files']
            assert f['digest']==digest and f['path']==p and f['language']=='Go' and not f['executable']
            v={k:x for k,x in f.items() if k!='path'}
            assert terminal is None or v==terminal
            terminal=v
        if error:assert error==stop
    root=status[base] or status[tree]
    planes=[0,0]
    gates={}
    if not root:
        for i,layer in enumerate(layers[::-1]):
            # reachable coverage checked separately below
            for j,k in enumerate(layer):
                if status.get(k):
                    planes[j]|=1<<i
                    gates[str(2*i+j)]=status[k]
        for layer in layers:
            if all(status[k] for k in layer):
                assert terminal is None
                break
            assert all(k in status for k in layer)
        else:
            if status[blob]:terminal=status[blob]
            assert terminal
    return Index(pin,tuple(planes),root,gates,terminal,h)

