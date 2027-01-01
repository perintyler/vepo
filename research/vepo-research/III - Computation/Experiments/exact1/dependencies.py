import json,sys,tarfile,tomllib,hashlib
from pathlib import Path
T=Path(sys.argv[1])
reg=Path.home()/'.cargo/registry'
index='index.crates.io-1949cf8c6b5b557f'
missing=set((T/'missing').read_text().splitlines())
sums={}
with tarfile.open(T/'dependency.tgz','w:gz') as tar:
 for p in tomllib.loads(Path('Cargo.lock').read_text())['package']:
    if 'source' not in p: continue
    assert p['source']=='registry+https://github.com/rust-lang/crates.io-index'
    name=p['name']
    sub=str(len(name)) if len(name)<3 else ('3/'+name[0] if len(name)==3 else name[:2]+'/'+name[2:4])
    key=Path('index')/index/'.cache'/sub/name
    if not any(mem.name==str(Path('local/registry')/key) for mem in tar.getmembers()):
        tar.add(reg/key,arcname=str(Path('local/registry')/key))
    crate=name+'-'+p['version']+'.crate'
    sums[crate]=p['checksum']
    if crate in missing and not name.startswith(('windows','winapi','linux-raw-sys','android_','wasm-bindgen')):
        key=Path('cache')/index/crate
        assert hashlib.sha256((reg/key).read_bytes()).hexdigest()==p['checksum']
        tar.add(reg/key, arcname=str(Path('local/registry')/key))
 (T/'sums.json').write_text(json.dumps(sums))
 tar.add(T/'sums.json',arcname='sums.json')
