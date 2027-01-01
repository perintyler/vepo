from adapter import Family
from collections import Counter
import hashlib,subprocess,re

def classify(data):
    if not (1<=len(data)<=1024 and data.isascii() and b'\0' not in data):return
    mask=bytearray(b'0'*len(data))
    key=[]
    p=tails=0
    for hit in re.finditer(rb'\w+',data):
        i,j=hit.span()
        if hit[0]==b'func' or data[i] not in b'qf' or not (2<=j-i<=63):continue
        if j==len(data):return
        key.append(data[p:i+1])
        p=j
        mask[i:j]=b'1'*(j-i)
        tails+=j-i-1
    if key:return (*key,data[p:]),bytes(mask),tails
class Anchor(Family):
    def __init__(self,read,digest,registered,executable,probe,recipe):
        self.registered=frozenset(registered)
        self.read,self.digest=read,digest
        self.probe=probe
        self.tool=(hashlib.sha256(executable.read_bytes()).hexdigest(),hashlib.sha256(probe.read_bytes()).hexdigest())
        assert recipe==self.tool and recipe[1]=='2ad7a0981068186478d4bed57f5b6b39dc0f7929fd8a61d3383a0618ce1e3421'
        self.cost=Counter()
        self.cover={}
    def project(self,data,event):
        self.cost['discovery_bytes']+=len(data)
        found=classify(data)
        if not found:
            event['reject']='outside'
            return False,None
        key,mask,tails=found
        event['tails']=tails
        self.cost['key_bytes']+=sum(map(len,key))
        if key not in self.cover:
            req=f'{len(data)} 0\n'.encode()+data+mask
            self.cost.update(probes=1,sent=len(req))
            assert self.cost['probes']<=50
            p=subprocess.run([self.probe],input=req,capture_output=True,check=True,timeout=15)
            row,=p.stdout.decode().splitlines()
            event['anchor']=row
            h,label=row.split('\t')
            v,pre,post,depth,steps,inside,dec,slots,reps=map(int,h.split())
            self.cost.update(steps=steps,decisions=dec,slots=slots,reps=reps)
            good=not v and not ((pre|post)&~8) and depth>=0 and inside==tails and label=='clean'
            self.cover[key]=(good,event['pin'])
        good,pin=self.cover[key]
        if not good:
            event.update(reject='guard',refusal=pin)
            return False,None
        event['source']=pin
        return True,None
from logic import apply,indexed,pieces,C
class Online(Anchor):
    def install(self,plan):
        self.plan=plan
        self.roots={}
    def project(self,data,event):
        pin=event['pin']
        parent,E=self.plan[pin]
        if parent==pin:
            yes,issue=super().project(data,event)
            if yes and pin not in self.roots:
                C.clear()
                self.roots[pin]=(data,[pieces(data)])
                self.cost.update(setup=len(data),nodes=C['new'])
            return yes,issue
        if parent not in self.roots:
            event['reject']='no_parent'
            return False,None
        s,idx=self.roots[parent]
        event['base']=parent
        event['edits']=[(a,b,v.decode()) for a,b,v in E]
        t=apply(s,E)
        self.cost.update(reconstruct=len(t) if t else 0,compare=len(data))
        if t!=data:
            event['reject']='description'
            return False,None
        C.clear()
        m=Counter()
        ok=indexed(len(s),s.__getitem__,E,m,idx,32)
        self.cost.update(C)
        self.cost.update(m)
        event.update(work=dict(C),splice=dict(m))
        if not ok:
            event['reject']='unproved'
            return False,None
        event['source']=parent
        return True,None

