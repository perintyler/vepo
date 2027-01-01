from ablate838 import *
from separator840 import run
E=Path(__file__).parent
if __name__=='__main__':
    bad={(r['key'],r['j'],r['tag']):r for r in map(json.loads,(E.parent/'ablate838/main.log').read_text().splitlines()) if 'unknown' in r}
    for key,j,args in cases():
        for tag,data in inputs(args):
            if (key,j,tag) not in bad:continue
            gc.collect()
            out=dict(key=key,j=j,tag=tag)
            try:
                counts,front=run(data,out)
                out.update(counts=counts,front=front)
            except OverflowError as exc:out['unknown']=str(exc)
            print(json.dumps(out,sort_keys=True),flush=True)
            old=bad[key,j,tag]
            if 'counts' in old and 'front' in out:
                assert old['counts']==json.loads(json.dumps(counts))
                for d,items in front.items():
                    assert old['outer'][str(d)][:4]==[*items[0][:2],*items[-1][:2][::-1]]
