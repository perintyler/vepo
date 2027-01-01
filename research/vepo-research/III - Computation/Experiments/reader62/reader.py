from dataclasses import dataclass
from contextlib import contextmanager
import json,subprocess,select
@dataclass(frozen=True)
class Witness:
    delta: str
    path: str
    executable: bool
    digest: str

def combine(request,w,row,digest,source):
    if w!=source:raise ValueError('witness differs from trusted setup')
    assert request==(w.delta,w.path)==(row['delta_id'],row['path'])
    assert type(w.executable) is bool and row['exists'] is True
    content=row['content'].encode('utf-8')
    assert w.digest==row['digest']==digest(content)
    if 'executable' in row:assert w.executable is row['executable']
    return dict(delta_id=w.delta,path=w.path,executable=w.executable,content=row['content'])

@contextmanager
def server(args,root,env,witnesses,digest,ledger):
    if not __debug__:raise RuntimeError('requires active checks')
    trusted=witnesses.copy()
    with subprocess.Popen(args,cwd=root,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
        def send(method,params,tag):
            msg=dict(jsonrpc='2.0',method=method,params=params)
            if tag:msg['id']=tag
            raw=json.dumps(msg,separators=(',',':')).encode()+b'\n'
            p.stdin.write(raw)
            p.stdin.flush()
            if not tag:return
            if not select.select([p.stdout],[],[],10)[0]:raise TimeoutError(method)
            output=p.stdout.readline()
            packet=json.loads(output)
            assert packet['jsonrpc']=='2.0' and packet['id']==tag
            ledger.append(dict(request=msg,response=packet,tx=len(raw),rx=len(output)))
            return packet
        try:
            version='2024-11-05'
            hello=send('initialize',dict(protocolVersion=version,capabilities={},clientInfo=dict(name='fixture',version='1')),1)
            assert hello['result']['protocolVersion']==version and hello['result']['serverInfo']['name']=='vepo'
            send('notifications/initialized',{},0)
            def read(pin,path):
                assert len(ledger)<=150
                msg=send('tools/call',dict(name='vepo_read',arguments=dict(path=path,delta=pin)),len(ledger)+1)
                res=msg.get('result',{})
                if res.get('isError') or 'error' in msg or res.get('structuredContent',{}).get('exists') is False:
                    return subprocess.CompletedProcess(args,1,'',json.dumps(msg))
                row=res['structuredContent']
                text,=res['content']
                assert text['type']=='text' and json.loads(text['text'])==row
                data=combine((pin,path),witnesses[pin,path],row,digest,trusted[pin,path])
                return subprocess.CompletedProcess(args,0,json.dumps(data),'')
            yield read
        finally:
            p.stdin.close()
            assert p.wait(timeout=10)==0
            assert not p.stdout.read()
