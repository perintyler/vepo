from analysis import *
def finalfiles():
    fs={p.name:p.read_bytes()for p in (base/'base').glob('*.py')}
    fs.update({p.name:p.read_bytes()for p in (base/'final').glob('*.py')})
    return fs
def full():
    files=finalfiles()
    for p in [*(root/'wave5/held').glob('*.py'),root/'wave5/cross.py',*(root/'wave7').glob('adjudicate_*.py')]:files[p.name]=p.read_bytes()
    return attempt(files,{'full':original+['held_P','held_B','held_Q','held_R','cross','adjudicate_B','adjudicate_Q']})
def mutation_checks():
    def one(args):
        n,title,p,code,test,witness=args
        out=attempt({**finalfiles(),p:code},{n:original})
        return n,out
    with cf.ThreadPoolExecutor(3)as pool:return dict(pool.map(one,[arg for arg in variants()if arg[0]in load('results')['viable']]))
def historical():
    sys.path.append(str(root/'wave7'))
    import matrix
    def one(args):
        c,k,b,origin=args
        p=mods[c]+'.py'
        before=attempt({**{f.name:f.read_bytes()for f in (base/'base').glob('*.py')},p:b},{'old':original})
        after=attempt({**finalfiles(),p:b},{'new':original})
        return c+'/'+k,dict(origin=origin,before=before,after=after)
    inputs=[]
    for c in mods:
        source,meta=matrix.inventory(c)
        for k,b in source.items():
            if k.startswith('code/'):inputs.append((c,k,b,meta[k]))
    with cf.ThreadPoolExecutor(3)as pool:return dict(pool.map(one,inputs))
if __name__=='__main__':
    if sys.argv[1]=='full':
        v=full()
        print(sys.version,v)
        save(base/('validation-'+str(sys.version_info.minor)+'.json'),v)
    elif sys.argv[1]=='mutants':
        out=mutation_checks();save(base/'detection.json',out)
        print({k:t['groups'][k]['failures'][:1]+t['groups'][k]['errors'][:1]for k,t in out.items()})
    else:
        out=historical();save(base/'historical.json',out)
        for k,r in out.items():
            before,after=r['before']['groups']['old'],r['after']['groups']['new']
            if good(before):print(k[:10],r['origin'][0][0],good(after),after['details'][:1])
