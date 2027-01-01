from matrix import *
def check(c,k,repair=False):
    raw=common(c)
    f=modules[c]+'.py'
    if repair:raw[f]=(base/'repair'/f).read_bytes()
    elif k!='reference':raw[f]=(root/'wave4/code'/k/f).read_bytes()
    name='adjudicate_'+c
    raw[name+'.py']=(base/(name+'.py')).read_bytes()
    with tempfile.TemporaryDirectory()as tmp:
        for path,data in raw.items():(Path(tmp)/path).write_bytes(data)
        return json.loads(sp.check_output([sys.executable,'-I','-B','-c',runner,name],cwd=tmp))
def original():
    return {c+'/'+k:check(c,k)for c,choices in [('Q',['reference','v4a0']),('B',['reference','v4a4','v4a7'])]for k in choices}
if __name__=='__main__':
    res=original()
    write(base/'adjudicated.json',res)
    for k,(r,*_) in res.items():print(k,r['n'],len(r['errors']),len(r['failed']))
