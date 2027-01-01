from reader912 import lexical,pack,subprocess
from buffer881 import gc,json,Path,Budget,sys,sources
from rust_observations import parse,check_positions,reader
from source_space import Existential,shapes
from occurrence_counts import terms
from collections import defaultdict,Counter
E=Path(__file__).parent

def check(binary,seq):
    data=bytearray()
    for group in seq:
        data.extend(pack('<I',len(group)))
        for b in group:data.extend(pack('<I',len(b))+b)
    out=subprocess.check_output([binary],input=data+bytes(4))
    result=[tuple(map(int,r.split())) for r in out.splitlines()]
    assert len(result)==len(seq)
    return result

def controls(binary):
    unicode=['é +\n'.encode(),b'= r#"x"#\n',b'suffix\n']
    cases=[unicode,[b'/* a /* b */ c */\n',b'{(a)}\n'],[b'// hi\n',b'fn f(){}\n'],
           [b'// hi',b'fn f(){}\n'],[b'+',b'='],[b'r#"x"#',b'suffix'],[b'a',b'b']]
    got=check(binary,cases)
    print(json.dumps(got),flush=True)
    assert [x for x,n in got]==[1,1,1,0,0,0,0]
if __name__=='__main__':
    with lexical() as binary:controls(binary)
