from pathlib import Path
import hashlib,json,sys,subprocess as sp
base=Path(__file__).resolve().parent
root=base.parent
parent=(root/'maintenance.id').read_text().strip()
prefix='three.psur2dmR-wave6-'
def read(name):return json.loads((base/(name+'.json')).read_bytes())
def save(name,value):(base/(name+'.json')).write_text(json.dumps(value,indent=1))
def cli(*args,data=None):return sp.check_output([root/'union',*args],input=data)
def head(name):return json.loads(cli('op','log','--ref',name,'-l','1','--json'))[0]['new_delta_id']
def path(f):return 'research/context/'+f
def files(letters):return [f for c in letters for f in (c+'.py','test_'+c+'.py')]
names=read('assignment')
def verify(pin,f,data):
    v=json.loads(cli('read',pin,path(f),'--json'))
    if v['delta_id']!=pin or v['path']!=path(f) or v['executable'] or v['content'].encode()!=data:raise ValueError(f)
    return dict(bytes=len(data),sha=hashlib.sha256(data).hexdigest(),mode=False)
def parse(text,letters):
    out={};f=None
    for line in text.splitlines(keepends=True):
        if line.startswith('@@ '):
            f=line[3:].strip().removeprefix('research/context/')
            if f not in files(letters) or f in out:raise ValueError(f)
            out[f]=''
        elif f is not None:out[f]+=line
        elif line.strip():raise ValueError('text before first header')
    if not out:raise ValueError('empty')
    return out
def submit(k,text):
    d=base/'submissions'/k
    d.mkdir(exist_ok=False)
    (d/'input.txt').write_text(text)
    parts=parse(text,names[k][1])
    batch=[dict(path=path(f),content=s,expected_digest='<missing>')for f,s in parts.items()]
    cli('edit',prefix+k,'--batch','-','--expected-delta-id',parent,data=json.dumps(batch).encode())
    pin=head(prefix+k)
    for f,s in parts.items():
        verify(pin,f,s.encode())
        (d/f).write_text(s)
    print(pin)
if __name__=='__main__':
    if sys.argv[1]=='init':
        for k in names:cli('fork',parent,prefix+k)
    else:submit(sys.argv[1],sys.stdin.read())
