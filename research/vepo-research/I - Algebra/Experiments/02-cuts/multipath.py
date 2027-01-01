from pathlib import Path
# Upper history and path-local decisions must both survive reuse across paths.
base=Path(__file__).resolve().parents[1]/'01-frontier'/'witness.py'
src=base.read_text().split("    p='f.txt'")[0]
src=src.replace("    git('add','.')", """    for name in ('a.txt','b.txt','c.txt'):
        (root/name).write_text('old\\nmid\\nold\\n')
    git('add','.')""")
exec(src+"""
    v('new','shared')
    for p in ('a.txt','b.txt','c.txt'):
        edit('shared',p,'center\\nmid\\ncenter\\n')
    for side in ('one','two'):
        v('fork','shared',side)
        for p in ('a.txt','b.txt','c.txt'):
            edit(side,p,('left\\nmid\\ncenter\\n' if side=='one' else 'center\\nmid\\nright\\n'))
        edit(side,'s.ts',obj(1,0) if side=='one' else obj(0,1))
    for name,sides in [('ab',['one','two']),('ba',['two','one'])]:
        assert join(name,'s.ts',*sides)==(obj(1,1),[])
        for path in ('a.txt','b.txt','c.txt'):
            assert observe(name,path)==('left\\nmid\\nright\\n',[])
""")
