"""Exercise attribution, dropping and selecting both sides in the disposable fixture."""
from pathlib import Path
exec(Path(__file__).with_name('witness.py').read_text()+"""
    for name,source,expected in [('dup','L',obj(1,0)),('anc','L2',obj(2,0))]:
        conflict=json.loads(v('conflicts',name,'--json'))[0]
        expected_by_id={read(source,p)['delta_id']:expected,read('R',p)['delta_id']:obj(0,1)}
        for i,side in enumerate(conflict['sides']):
            result=name+str(i)
            v('fork',name,result)
            v('resolve',result,conflict['id'],'--side',str(i))
            assert observe(result,p)==(expected_by_id.pop(side['delta_id']),[])
        assert not expected_by_id
        v('resolve',name,conflict['id'],'--drop')
        assert observe(name,p)==(obj(0,0),[])
""")
