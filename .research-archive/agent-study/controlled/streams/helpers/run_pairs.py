import sys,concurrent.futures as cf,types
from pathlib import Path
H=Path(__file__).resolve().parent;S=H.parent
sys.path.insert(0,str(S/'focused'))
import panel
source=(S/'focused/retrieve.py').read_text()
assert source.count('other[3]-other[2]<16')==1
extra={}
exec(compile(source.replace('other[3]-other[2]<16','other[3]-other[2]<64'),'expanded.py','exec'),extra)
def run(rep,arm):
 namespace=dict(panel.do.__globals__,F=H/str(rep))
 if arm=='wide':namespace['regions']=extra['regions']
 types.FunctionType(panel.do.__code__,namespace)('intersperse',arm)
if __name__=='__main__':
 for rep in range(1,5):
  with cf.ThreadPoolExecutor(2) as p:
   tasks=[p.submit(run,rep,a) for a in (['wide','short'] if rep%2 else ['short','wide'])]
   for f in tasks:f.result()
