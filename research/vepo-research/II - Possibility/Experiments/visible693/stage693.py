from alias690 import region
from image_policy import ImagePolicy
from image_direction import directions
import json
from pathlib import Path
def instance():
    a,H,out=region()
    doc=json.loads(Path(__file__).with_name('image_proof.json').read_bytes())
    return ImagePolicy(a.x,a.B,a.F,a.D,a.K,doc),doc
if __name__=='__main__':
    p,d=instance()
    print("projection",p.projection())
    print("pairs",p.lower_bound(d['pairs']))
    print("direction",directions(p))
