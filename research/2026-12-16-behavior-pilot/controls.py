"""On the rental, capture only source patches, and exercise gates on a synthetic tree."""
import pilot as p
from pathlib import Path
import tempfile, json, difflib, os
assert __debug__ and Path(os.environ['D'])==p.D and p.D.name.endswith('.noindex')
out=p.D/'controls'
out.mkdir()
results={}
with tempfile.TemporaryDirectory(dir=p.D) as t:
    p.home=home=Path(t)
    for task in ['dashboard','invoice','plans','independent','hash']:
        fx=p.fixture(task)
        for name,edits in fx['changes'].items():
            lines=[]
            for path,data in edits.items():
                old=fx['seed'][path] if fx['seed'] else p.get(fx['origin'],fx['anchor'],path).decode()
                new=data.decode() if data else ''
                lines.extend(difflib.unified_diff(old.splitlines(True),new.splitlines(True),'a/'+path,'b/'+path if data else '/dev/null'))
            (out/(task+'-'+name+'.diff')).write_text(''.join(lines))
    fx=p.fixture('invoice')
    root=p.setup('invoice',fx)
    base=p.rev(root,'HEAD')
    orig=p.base_files(root,base)
    assert orig==p.manifest(root)
    for tag,change in [('mode',lambda:(root/'smoke.sh').chmod(0o644)),
                       ('target',lambda:((root/'alias').unlink(),(root/'alias').symlink_to('invoice.py'))),
                       ('mixed',lambda:(root/'invoice.py').write_bytes(fx['expected']['T']['invoice.py'])),
                       ('absent',lambda:(root/'test_invoice.py').unlink())]:
        change()
        bad=p.manifest(root)
        assert bad!=orig
        results[tag]=list(p.delta_manifest(orig,bad))
        p.git(root,'reset','--hard','HEAD')
        assert p.manifest(root)==orig
    a={key:fx['changes'][key] for key in 'TL'}
    git=p.pin_git(root,base,a)
    vepo=p.pin_vepo(root,base,a)
    p.v(root,'edit','sibling-l','invoice.py','--stdin',stdin=b'def charge(ms): return 0\n')
    assert p.pins(root,base)!=vepo
    results['stale']='moved sibling detected'
    for method,frozen in [('git',git),('vepo',vepo)]:
        assert p.combine(root,method,'TL',frozen) is None
        results[method]='overlap rejected'
    try:p.pins(root,base)
    except AssertionError: results['conflicted_status']='refused'
    else:raise RuntimeError('expected conflicted trial in status')
p.write(out/'negative.json',results)
print(results)
