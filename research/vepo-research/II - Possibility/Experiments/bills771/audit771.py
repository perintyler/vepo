from effect_prices import witness
from effect_spectrum import EffectSpectrum
from order_blocks import Work
from source_effects import reader,SourceSpace,Grounded,instance,decode,read,REFS,read_snapshot,audit_mask
from repair_rules import valid,labels
from pathlib import Path
import ast,json

def main():
    before,after=map(read_snapshot,REFS)
    path=Path("research/possibility/effect_example.json")
    with reader() as binary:
        problem=SourceSpace(before,after,binary)
        inventory=Grounded(problem,binary)
        mapping,V,B,F,D,K,_=instance(problem,inventory)
        x=decode(read(path),mapping,V)
        assert valid(x,B)
        args=x,B,F,D,K
        obs={i:q for i,(_,q,n) in enumerate(K)}
        ix=EffectSpectrum(*args)
        assert max(ix.counts,key=ix.counts.get)==426
        lines=Path(__file__).with_name('scope.log').read_text().splitlines()
        images=set()
        for cheap in [False,True]:
            line=next(s for s in lines if s.startswith('exact double 426 '+str(cheap)+' '))
            r=int(line[:line.index('[')].split()[-1])
            d=frozenset(ast.literal_eval(line[line.index('['):line.index(']')+1]))
            w=Work()
            assert ix.select(426,r,w)==d and ix.address(d,w)==(426,r)
            bill,u,y,ctrl=witness(*args,d,426)
            mask={i for i in u if u[i]!=y[i]}
            assert valid(u,B) and valid(y,F)
            assert labels(x,obs)==labels(u,obs)==labels(y,obs)^d
            assert labels(x,D)==labels(y,D) and len(mask)==426
            audit=audit_mask(problem,inventory,u,F,D,K,mask,bill)
            audit['status']='verified'
            print('verified',cheap,bill,len(d),audit['source']['paths'],audit['source']['image'])
            print('audit',json.dumps(audit,sort_keys=True))
            images.add(audit['source']['image'])
        assert len(images)==2
if __name__=='__main__':main()
