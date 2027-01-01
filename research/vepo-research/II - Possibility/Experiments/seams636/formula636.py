import json
from pathlib import Path
from hashlib import sha256
def formulas():
    path=Path(__file__).parent.parent/'windows635'/'fixed.log'
    assert sha256(path.read_bytes()).hexdigest()=='b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f'
    for text in path.read_text().splitlines():
        if text.startswith('data '):
            i,j,V,core,added,D,examples=json.loads(text[5:])
            yield (i,j),V,list(map(tuple,core)),list(map(tuple,added)),dict(D),[set(z) for z in examples]
