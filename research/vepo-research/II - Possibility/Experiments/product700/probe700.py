from stage693 import instance
from product_proof import verify
from pathlib import Path
import json
def args():
    p,d=instance()
    f=json.loads(Path(__file__).with_name("repair_product.json").read_bytes())
    return p,d,f
if __name__=='__main__':
    p,d,f=args()
    print(verify(p,d,{i:(j,k,v,set(h)) for i,j,k,v,h in f["choices"]},dict(f["passive"]))[1])
