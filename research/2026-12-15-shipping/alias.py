"""Check whether a matching manifest and checksum imply new ownership after reassignment."""
from pathlib import Path
import os, tempfile, subprocess as sp, json, shutil
for method in ('repair','refresh'):
    with tempfile.TemporaryDirectory() as root:
        s,d=Path(root)/'seed',Path(root)/'slot'
        s.mkdir()
        (s/'pkg.js').write_text('seed')
        (s/'old.js').write_text('seed')
        shutil.copytree(s,d)
        (d/'pkg.js').unlink()
        os.link(s/'pkg.js',d/'pkg.js')
        with (d/'old.js').open('r+') as old:
            if method=='repair':
                sp.run(['rsync','-ac','--delete',str(s)+'/',str(d)+'/'],check=True)
            else:
                shutil.rmtree(d)
                shutil.copytree(s,d)
            assert not sp.check_output(['rsync','-acin','--delete',str(s)+'/',str(d)+'/'])
            (d/'pkg.js').write_text('slot')
            old.write('late')
            old.flush()
            print(json.dumps(dict(method=method,seed_unchanged=(s/'pkg.js').read_text()=='seed',late_write_isolated=(d/'old.js').read_text()=='seed')))
