"""Visible requirements. Run in an isolated Python process."""
from pathlib import Path
import sys,ast,types,dis,operator,builtins,hashlib
path=Path('more_itertools/more.py')
fn='FUNCTION'
def check():
 src=path.read_bytes()
 tree=ast.parse(src)
 node,=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==fn]
 if ast.get_docstring(node,clean=False) is not None:node.body=node.body[:1]
 else:node.body=[]
 assert hashlib.sha256(ast.dump(tree).encode()).hexdigest()=='STRUCTURE','Only change the implementation. Keep the signature, docstring and all other definitions.'
 sys.path.insert(0,str(path.parent.parent.resolve()))
 import more_itertools as mod
 func=getattr(mod,fn)
 def inspect(code):
  for ins in dis.get_instructions(code):
   assert not ins.opname.startswith('IMPORT'), 'No imports allowed'
   if ins.opname in ('LOAD_GLOBAL','LOAD_NAME'):
    assert ins.argval in vars(builtins) and ins.argval not in {'__import__','exec','eval','open','globals','locals','compile','__builtins__'}, 'External dependency: '+ins.argval
  for c in code.co_consts:
   if isinstance(c,types.CodeType):inspect(c)
 inspect(func.__code__)
 assert list(SMOKE)==EXPECTED
 print('portable smoke pass')
if __name__=='__main__':
 try:check()
 except Exception as e:
  print(type(e).__name__,str(e)[:180]);sys.exit(1)
