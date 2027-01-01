"""Single-path adapter for a registered, quiescent family with a pinned Git base."""
import ctypes as ct, hashlib, subprocess, json, re
from collections import Counter
def hasher(path):
    lib=ct.CDLL(str(path))
    init,update,finish=lib.blake3_hasher_init,lib.blake3_hasher_update,lib.blake3_hasher_finalize
    for method,types in [(init,[ct.c_void_p]),(update,[ct.c_void_p,ct.c_char_p,ct.c_size_t]),(finish,[ct.c_void_p,ct.c_void_p,ct.c_size_t])]:
        method.argtypes=types
        method.restype=None
    def digest(text):
        state=(ct.c_uint64*1024)()
        buf=ct.create_string_buffer(32)
        init(state);update(state,text,len(text));finish(state,buf,32)
        return buf.raw.hex()
    return digest

class Family:
    def __init__(self, read, digest, registered, model, executable, probe, recipe):
        assert model.isascii() and 0<len(model)<2048 and 0<model.count(b'@')<=64 and b'\0' not in model
        self.sites=[j for j,c in enumerate(model) if c==64]
        self.expansion=model
        self.registered=frozenset(registered)
        self.read,self.digest=read,digest
        self.probe=probe
        self.recipe=recipe
        self.tool=(hashlib.sha256(executable.read_bytes()).hexdigest(),hashlib.sha256(probe.read_bytes()).hexdigest())
        assert self.tool==recipe
        self.memo=None
        self.cost=Counter()
    def project(self,data,event):
        m=self.expansion
        self.cost['fit_bytes_upper']+=min(len(data),len(m))
        if len(data)!=len(m) or any((a not in (10,32) if b==64 else a!=b) for a,b in zip(data,m)):
            event['reject']='outside'
            return False,None
        word=sum((data[j]==10)<<i for i,j in enumerate(self.sites))
        if self.memo is None:
            stream=str(len(data)).encode()+b'\n'+data+bytes(49 if x==64 else 48 for x in m)
            self.cost['probes']+=1
            assert self.cost['probes']<=50
            process=subprocess.run([self.probe],input=stream,capture_output=True,check=True,timeout=15)
            event['counters']=process.stderr.decode().splitlines()
            _,row=process.stdout.decode().splitlines()
            info,label=row.split('\t')
            bad,steps,sums,diffs,fees,points,ref,active=map(int,info.split())
            event['anchor']=row
            self.cost['steps']+=steps
            assert ref==word and active>>len(self.sites)==0
            if bad:
                event['reject']='guard'
                return False,None
            self.memo=ref,active,label
        ref,active,label=self.memo
        event['word']=word
        if label=='clean':return True,None
        line,col,message=label.split(':',2)
        line=int(line)+(active&word).bit_count()-(active&ref).bit_count()
        assert line>0
        return True,dict(line=line,byte_column=int(col),message=message)
    def run(self,ids,path,native,recipe):
        results=[]
        events=[]
        for pin in ids:
            event={'pin':pin}
            events.append(event)
            if pin not in self.registered or path!='case.go' or recipe!=self.tool:
                event['reject']='scope'
            else:
                assert re.fullmatch('[0-9a-f]{64}',pin)
                self.cost['reads']+=1
                raw=self.read(pin,path)
                if raw.returncode:
                    event['read_failure']=[raw.returncode,raw.stderr]
                    event['reject']='read'
                else:
                    obj=json.loads(raw.stdout)
                    assert obj['delta_id']==pin and obj['path']==path and type(obj['executable']) is bool
                    data=obj['content'].encode('utf-8')
                    self.cost['bytes']+=len(data)
                    ok,issue=self.project(data,event)
                    if ok:
                        self.cost['digested']+=len(data)
                        file=dict(path=path,language='Go',digest=self.digest(data),executable=obj['executable'],issue=issue)
                        results.append(dict(status='parse_error' if issue else 'clean',delta_id=pin,draft=None,files=[file]))
                        continue
            self.cost['fallback']+=1
            row=native([pin],[path])
            self.cost['fallback_parses']+=row['parses']
            event['native']=row
            out,=row['report']['results']
            if 'read_failure' in event and out['status']!='unavailable':raise RuntimeError(('changed availability',event))
            results.append(out)
        return dict(report=dict(tool='tree-sitter',results=results),events=events,cost=dict(self.cost))

