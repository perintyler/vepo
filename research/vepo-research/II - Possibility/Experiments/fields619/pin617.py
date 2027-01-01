from pathlib import Path
import tomllib
from hashlib import sha256
here=Path(__file__).parent
ours=tomllib.loads((here/'Cargo.lock').read_text())['package']
slot=tomllib.loads(Path('Cargo.lock').read_text())['package']
for package in ours:
    if 'checksum' not in package:continue
    name=package['name']
    version=package['version']
    archive,=Path.home().glob(f'.cargo/registry/cache/*/{name}-{version}.crate')
    row,=[p for p in slot if p['name']==name and p['version']==version]
    assert sha256(archive.read_bytes()).hexdigest()==package['checksum']==row['checksum']
    print(name,version,row['checksum'])
