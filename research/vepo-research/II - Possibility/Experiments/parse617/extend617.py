from data617 import *
from trace_model import PACKAGES
from call_inventory import parse_calls,implications
import tarfile
from tempfile import TemporaryDirectory

def trace(B,buffers):
    with TemporaryDirectory(dir=os.environ['TMPDIR']) as tmp:
        root=Path(tmp)
        for package,digest in PACKAGES.items():
            archive,=Path.home().glob(f'.cargo/registry/cache/*/{package}.crate')
            assert sha256(archive.read_bytes()).hexdigest()==digest
            with tarfile.open(archive) as tar:tar.extractall(root,filter='data')
        tree,rust=(root/pkg for pkg in PACKAGES)
        reader=root/'errors'
        subprocess.run(['cc','-UNDEBUG','-O0','-I',tree/'include','-I',tree/'src','-I',rust/'src',here/'trace.c',tree/'src/lib.c',rust/'src/parser.c',rust/'src/scanner.c','-o',reader],check=True)
        data=b''.join(pack('<I',len(b))+b for b in buffers)+bytes(4)
        raw=subprocess.check_output([reader],input=data)
    assert len(raw)<40000000 and raw.count(b'\n')<400000
    rows=[]
    flags=[]
    for line in raw.decode().splitlines():
        if line.startswith('file '):
            flags.append(int(line[-1]))
            rows.append([])
        else:
            t,l,h,missing=line.rsplit(' ',3)
            rows[-1].append(('error',int(l),int(h),int(missing),t))
    assert len(rows)==len(buffers) and list(map(bool,rows))==flags
    return rows,flags

def supported(K,records,active,files,include=False):
    inverse={p:k for k,p in files.items()}
    names=defaultdict(set)
    calls=set()
    for j,items in enumerate(records):
        src=K[j][0]
        for kind,path,n in items:
            if kind=='D':names[src,path[0],n].add(j)
            elif kind=='C' or include:
                dest=(src,path[0]) if len(path)==1 else endpoint(path,inverse[src],files)
                if dest:calls.add((j,*dest,n))
    return {c:tuple(sorted(names[c[1:]])) for c in sorted(calls) if names[c[1:]]
            and all(not a[c[0]] or any(a[i] for i in names[c[1:]]) for a in active[:2])}

def check():
    B=Path(os.environ['BUILD'])
    K,parts,full,indexes,active,files=corpus()
    buffers=parts+full
    rows,err=syn(B,buffers)
    assert not err
    compare(parts,indexes,rows)
    tr,flags=trace(B,buffers)
    compare(parts,indexes,tr)
    m=len(parts)
    for n in [m]+list(map(len,indexes)):
        print('flags',n,sum(flags[:n]),sum(map(len,tr[:n])))
        flags=flags[n:]
        tr=tr[n:]
    print('unattached',sum(not any(mask[j] for mask in active[:2]) for j in range(m)))
    syn_rows=[[(t,p,n) for t,l,h,n,p in row] for row in rows[:m]]
    w=Work()
    tree=parse_calls(parts,w)
    a,b=[Counter((j,r) for j,row in enumerate(table) for r in row if r[0]!='G') for table in [tree,syn_rows]]
    for key,M in [('missing',b-a),('extra',a-b)]:
        print(key,Counter(t[0] for j,t in M.elements()),list(M)[:4])
    base=supported(K,tree,active,files)
    assert len(base)==2375
    models={}
    V=json.loads((here.parent/'compose584/main.log').read_text().splitlines()[0][6:])[3]
    for row in (here.parent/'physical615/suite.log').read_text().splitlines():
        if row.startswith('ok '):
            tag=row.split()[1]
            z=int(row.split()[4],16)
            models[tag]=labels(K,{i:bool(z>>i&1) for i in V})
    for key,records,extra in [('tree',tree,False),('syn',syn_rows,False),('extended',syn_rows,True)]:
        rules=supported(K,records,active,files,extra)
        clauses={c for r,prov in rules.items() for c in implications(K,r[0],prov)}
        print('law',key,len(rules),len(clauses),len({t[0] for t in rules}),'new',len(rules.keys()-base.keys()),'lost',len(base.keys()-rules.keys()),'changed',sum(prov!=base[r] for r,prov in rules.items() if r in base))
        for name,mask in models.items():
            absent={r:provider for r,provider in rules.items() if mask[r[0]] and not any(mask[i] for i in provider)}
            print('missing-provider',key,name,len(absent),list(absent.items())[:3])
    payload=json.dumps([K,active,[[[t,list(p),n] for t,p,n in row] for row in syn_rows],[[list(k),p] for k,p in sorted(files.items())]],separators=(',',':'))
    assert len(payload)<16000000
    print('cache',sha256(payload.encode()).hexdigest())
    (B/'parse.json').write_text(payload)

if __name__=='__main__':check()
