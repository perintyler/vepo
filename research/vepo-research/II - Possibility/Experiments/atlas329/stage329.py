from source_ordinal import *
from source import fetch
import sys
ix=json.loads((Path(__file__).parent.parent/'obligations11'/'sources.json').read_bytes())
D=[fetch(ix,sys.argv[1],ref)for ref in REFS]
atlas=Atlas(*D,'derive')
print('mapping',atlas.mapping,atlas.total,atlas.work,atlas.build,flush=True)
assert sha256(str(atlas.total).encode()).hexdigest()=='c63e86b32a8ba000ff47ac8e039ac4164383813f8dc1399771f75dfe486bca04'
print('sizes',json.dumps(atlas.sizes),flush=True)
print('endpoints',atlas.certify(*D),atlas.build,atlas.query,flush=True)
