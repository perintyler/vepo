import sys
from pathlib import Path
from itertools import combinations
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'step27'))
import count
assert count.ruler(3)==[0,1,4]
codes={('0','00'):'P',('0','1'):'W',('00','10'):'Z',('10','11'):'O'}
for mask in range(8):
    edges={edge for i,edge in enumerate(combinations(range(3),2)) if mask>>i&1}
    menus,length,g,q=count.build([0,1,4],edges)
    assert (g,q)==(11,44)
    assert length==3323+sum(47-d for i,d in enumerate((11,44,33)) if mask>>i&1)
    assert len(menus)==length-132
    print(''.join(codes[p] for p in menus))
