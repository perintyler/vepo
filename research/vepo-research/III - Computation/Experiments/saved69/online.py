"""One registered, quiescent, single-comment family. Inherit reader62 binding."""
from adapter import Family
from collections import Counter
import hashlib,subprocess
class Online(Family):
    def __init__(self,read,digest,registered,model,executable,probe,recipe):
        assert model.isascii() and 0<len(model)<2048 and b'\0' not in model
        self.width=model.count(b'@')
        assert self.width and b'@'*self.width+b'\n' in model
        self.offset=model.index(b'@')
        self.expansion=model
        self.registered=frozenset(registered)
        self.read,self.digest=read,digest
        self.probe=probe
        self.tool=(hashlib.sha256(executable.read_bytes()).hexdigest(),hashlib.sha256(probe.read_bytes()).hexdigest())
        assert recipe==self.tool
        self.cost=Counter()
        self.cover=[]
    def project(self,data,event):
        m=self.expansion
        self.cost['fit_bytes_upper']+=min(len(data),len(m))
        if len(data)!=len(m) or any((a not in (10,32) if b==64 else a!=b) for a,b in zip(data,m)):
            event['reject']='outside'
            return False,None
        w=data.count(b'\n',self.offset,self.offset+self.width)
        event['weight']=w
        for piece in self.cover:
            self.cost['range_tests']+=1
            if piece[0]<=w<=piece[1]:break
        else:
            payload=f'{len(data)} 0 0\n'.encode()+data+bytes(49 if b==64 else 48 for b in m)
            self.cost.update(probes=1,sent=len(payload))
            assert self.cost['probes']<=50
            p=subprocess.run([self.probe],input=payload,capture_output=True,check=True,timeout=15)
            _,row=p.stdout.decode().splitlines()
            h,label=row.split('\t')
            bad,k,l,r,active,steps,ops,checks,tests,var,forced=map(int,h.split())
            counts=list(map(int,p.stderr.decode().split()))
            event.update(anchor=row,counts=counts)
            self.cost.update(dict(zip(['sites','skip','extra','local_fail','join','heads'],counts,strict=True)))
            self.cost.update(steps=steps,ops=ops,checks=checks,tests=tests,variable=var)
            assert k==w and l<=k<=r<=self.width and not forced
            if bad:
                event['reject']='guard'
                return False,None
            if label=='clean':output=None
            else:
                line,col,msg=label.split(':',2)
                output=(int(line)-k*active,int(col),msg,active)
            for start,end,_,prev in self.cover:
                if start<=r and end>=l:assert prev==output
            piece=(l,r,event['pin'],output)
            self.cover.append(piece)
        l,r,source,result=piece
        event.update(source=source,interval=[l,r])
        if result is None:return True,None
        base,col,msg,active=result
        assert base+w*active>0
        return True,dict(line=base+w*active,byte_column=col,message=msg)
