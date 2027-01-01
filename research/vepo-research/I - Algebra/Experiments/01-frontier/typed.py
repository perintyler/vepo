"""Reuse the CLI fixture setup, varying the initial tree before Git creation."""
from pathlib import Path
source = Path(__file__).with_name("witness.py").read_text().split("    p='f.txt'")[0]
source = source.replace("    git('add','.')", """    (root/'tool').write_text('run\\n')
    (root/'tool').chmod(0o755)
    (root/'link').symlink_to('tool')
    git('add','.')""")
exec(source + """
    def denied(name,a,b,pattern):
        try: v('compose',a,b,'--as',name)
        except RuntimeError as e:
            print(name, e.args[1:],flush=True)
            assert pattern in str(e).lower()
            try: v('log',name)
            except RuntimeError: return
            raise AssertionError('unexpected output ref')
        raise AssertionError('unexpected merge')
    v('new','t')
    for d in ['move','change','remove','file','nested','empty']:
        v('fork','t',d)
    v('mv','move','tool','moved')
    edit('change','tool','different\\n')
    v('rm','remove','link')
    for d,p in [('file','foo'),('nested','foo/bar')]:
        v('edit',d,p,'--expected-delta-id',read(d,'tool')['delta_id'],'--stdin',data='hi')
    denied('badpath','file','nested','foo')
    for name,args in [('forward',['move','change','remove']),('reverse',['remove','change','move','empty'])]:
        result=join(name,'moved',*args)
        assert result==('different\\n',[]) and read(name,'moved')['executable']
        for p in ['link','tool']:
            try: read(name,p)
            except RuntimeError as e:
                print('absent',p,e.args[1:])
                assert 'not found' in str(e).lower() or 'does not exist' in str(e).lower()
            else: raise AssertionError(p)
    (root/'tool').chmod(0o644)
    git('add','.')
    git('-c','user.name=fixture','-c','user.email=a@example.invalid','commit','-qm','chmod')
    v('new','other')
    denied('badbase','change','other','base')
    print('ok',flush=True)
""")
