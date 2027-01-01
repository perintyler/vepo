from pathlib import Path
import subprocess as sp,json,hashlib,sys,random,shutil
base=Path(__file__).resolve().parent
root=base.parent
seed=(root/'observations.id').read_text().strip()
authors='abcdefghij'
groups={'sol1':'a','solFree':'bc','solSplit':'de','luna1':'f','lunaFree':'gh','lunaSplit':'ij'}
prefix='three.psur2dmR-wave9-complete-'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(k,v):(base/(k+'.json')).write_text(json.dumps(v,indent=1))
def read(k):return json.loads((base/(k+'.json')).read_bytes())
def cli(*args,data=None):return sp.check_output([root/'union',*args],input=data)
def head(tag):
    rows=json.loads(cli('op','log','--ref',tag,'-l','1','--json'))
    return rows[0]['new_delta_id']if rows else None
def submitted(k):
    return {'research/portfolios/'+k+'/'+p.name:p.read_bytes()for p in sorted((base/'submissions'/k).glob('*.py'))}
def verify(pin,files):
    items={}
    for f,raw in files.items():
        v=json.loads(cli('read',pin,f,'--json'))
        assert v['delta_id']==pin and v['path']==f and not v['executable'] and v['content'].encode()==raw
        items[f]=dict(sha=sha(raw),size=len(raw))
    return dict(pin=pin,files=items)
def write(k,files):
    tag=prefix+k
    if not head(tag):cli('fork',seed,tag)
    assert files
    if head(tag)==seed:
        batch=[dict(path=f,content=b.decode(),expected_digest='<missing>') for f,b in files.items()]
        cli('edit',tag,'--batch','-','--expected-delta-id',seed,data=json.dumps(batch).encode())
    return verify(head(tag),files)
def bind():
    sys.path.insert(0,str(root))
    from audit import collect
    rows=[];receipts={}
    def add(name,item):
        receipts[name]=item
        rows.append(dict(tag=name,paths=['research/spacecalc/frontier.py','research/spacecalc/decisions.py']+list(item['files']),deltas=[item['pin']]))
    for k in authors:
        add(k,write(k,submitted(k)))
    for g,people in groups.items():
        inputs=[receipts[k]['pin']for k in people]
        pin=inputs[0]
        if len(people)>1:
            tag=prefix+g
            if not head(tag):cli('compose',*inputs,'--as',tag,'--fail-on-conflict')
            pin=head(tag)
            assert '0 conflicts)' in cli('diff',pin).decode().splitlines()[0]
        add(g,verify(pin,{f:raw for k in people for f,raw in submitted(k).items()}))
    save('batch',rows);save('receipts',receipts)
    for binary in ('count0','countchecked','countunion'):
        out=list(collect(binary,rows));save(binary,out);print(binary,[r['n']for r in out])
    batch=''.join(json.dumps(dict(deltas=r['deltas'],paths=r['paths']))+'\n'for r in rows)
    save('reports',[json.loads(line)for line in cli('syntax','--stream',data=batch.encode()).splitlines()])
def anonymize():
    items=[]
    for k in authors:
        files=sorted((base/'submissions'/k).glob('*.py'))
        selected=sorted({p.stem[-1]for p in files})
        print(k,selected,sum(p.stat().st_size for p in files))
        for c in selected:items.append((k,c))
    random.Random(172903).shuffle(items)
    keys={}
    for i,(k,c) in enumerate(items):
        label=f'{c}{i:02d}'
        keys[label]=[k,c]
        d=base/'review'/label
        d.mkdir(exist_ok=True)
        for p in (base/'submissions'/k).glob('*'+c+'.py'):shutil.copy(p,d/p.name)
    save('keys',keys)
if __name__=='__main__':
    anonymize()
    bind()
