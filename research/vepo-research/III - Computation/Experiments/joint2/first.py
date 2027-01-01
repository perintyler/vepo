"""Availability slice only. Keep final case.ts fixed at 1."""
import hashlib,json,shutil,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'joint1'))
from observer import Observer,require

def trial(root):
    exe=shutil.which("vepo")
    o=Observer(exe,root)
    version=o.run(exe,"--version")
    require('(2bb27f6, clean)' in version,version)
    git=lambda *a:o.run("git",*a)
    git("init","-qb","main")
    case="export const field = 1;\n"
    guard="export const guard = true;\n"
    (root/"case.ts").write_text(case)
    (root/"guard.ts").write_text("export const guard = false;\n")
    git("add","case.ts","guard.ts")
    git("update-index","--chmod=+x","guard.ts")
    git("commit","-qm","base")
    def loose(path):
        oid=git("rev-parse","HEAD:"+path)
        return root/".git"/"objects"/oid[:2]/oid[2:]
    obj=loose('guard.ts')
    original=obj.read_bytes()
    wrong=loose('case.ts').read_bytes()
    require(original!=wrong,'object controls')
    o.cli("init")
    o.cli("new","base")
    base=o.read("base","case.ts")["delta_id"]
    labels={}
    paths=["case.ts","probe.ts","guard.ts"]
    modes={}
    meta={}
    for v in (0,1):
        name='cell'+str(v)
        o.cli('fork',base,name)
        probe='// '+'0'*(1+v)+'\n'
        edits=[dict(path='guard.ts',content=guard),dict(path='probe.ts',content=probe,expected_digest='<missing>')]
        o.cli('edit',name,'--expected-delta-id',base,'--batch','-',data=json.dumps(edits))
        pin=o.read(name,'probe.ts')['delta_id']
        fields=[o.read(pin,p) for p in paths]
        require([r['content'] for r in fields]==[case,probe,guard],fields)
        require(all(r['delta_id']==pin for r in fields),fields)
        modes[pin]=[r['executable'] for r in fields]
        require(modes[pin]==[False,False,True],fields)
        labels[pin]='F' if '00' in fields[1]['content'] else 'T'
        meta[pin]=fields
    require(list(labels.values())==['T','F'],labels)
    yes,no=labels
    ids=[yes,no,yes]
    out={}
    def check(tag,paths,expected,message=None):
        r=o.compare(ask,ids,paths)
        rows=r['warm']['report']['results']
        observed=''
        for i,row in zip(ids,rows,strict=True):
            require(row['delta_id']==i,row)
            if message:
                require(row['status']=='unavailable' and message in row['error'] and 'files' not in row,row)
                observed+='U'
            else:
                require(row['status']=='clean',row)
                require([f['path'] for f in row['files']]==paths,row)
                require([f['executable'] for f in row['files']]==modes[i],row)
                require([f['digest'] for f in row['files']]==[f['digest'] for f in meta[i]],row)
                observed+=labels[i]
        require(observed==expected,r)
        out[tag]=dict(observed=observed,**r)
    with o.stream() as ask:
        check('normal',paths,'TFT')
        obj.unlink()
        try:
            check('loss',paths,'UUU','missing Git object')
            check('prior',['probe.ts','absent.ts','guard.ts'],'UUU','missing file absent.ts')
            obj.write_bytes(wrong)
            check('corrupt',paths,'UUU','integrity failure')
        finally:
            obj.write_bytes(original)
        check('restored',paths,'TFT')
    require(out['normal']['warm']['report']==out['restored']['warm']['report'],out)
    require(o.requests<=60 and o.calls+1<=80,(o.requests,o.calls))
    return dict(version=version,sha=hashlib.sha256(Path(exe).read_bytes()).hexdigest(),paths=paths,
        meta=meta,base=base,sessions_and_commands=o.calls+1,requests=o.requests,occurrences=o.occurrences,phases=out)
with tempfile.TemporaryDirectory(prefix="availability-") as d:
    print(json.dumps(trial(Path(d)),sort_keys=True,indent=2))
