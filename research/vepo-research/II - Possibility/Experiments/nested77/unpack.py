import sys,tomllib,tarfile,hashlib
from pathlib import Path
m=tomllib.loads(Path("Cargo.lock").read_text())['package']
for name,version in [('tree-sitter','0.25.10'),('tree-sitter-rust','0.23.3')]:
    p,=[x for x in m if x['name']==name and x['version']==version]
    file,=list(Path.home().glob(f'.cargo/registry/cache/*/{name}-{version}.crate'))
    assert hashlib.sha256(file.read_bytes()).hexdigest()==p['checksum']
    print(name,version,p['checksum'])
    with tarfile.open(file) as t:
        t.extractall(sys.argv[1],filter='data')
