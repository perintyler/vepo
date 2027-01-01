from pathlib import Path
import ast
here=Path(__file__).parent
class Checked(ast.NodeTransformer):
    def visit_Assert(self,node):
        return ast.Expr(ast.Call(ast.Name('require',ast.Load()),[node.test],[]))
    def visit_Compare(self,node):
        if len(node.ops)==1 and isinstance(node.ops[0],ast.NotEq) and ast.unparse(node.comparators[0])=='None':
            node.ops=[ast.IsNot()]
        return node
def chunk(src,a,b):
    s=(here.parent/src.split('/')[0]/(src.split('/')[-1]+'.py')).read_text()
    return s[s.index(a):s.index(b,s.index(a)) if b else None]
def build(name,parts,rename):
    code='\n'.join(parts)
    for k,v in rename.items():code=code.replace(k,v)
    tree=Checked().visit(ast.parse(code))
    (here/name).write_text('\n\n\n'.join(ast.unparse(n) for n in tree.body)+'\n')
build('ordinal_diagram.py',[
    '"""Exact integer edge-weighted diagrams for nonnegative clause elimination."""',
    'from collections import defaultdict\nfrom heapq import heappop, heappush\nfrom itertools import combinations\nfrom math import gcd\nfrom migration_check import require',
    chunk('incidence322','def order322','def reduced322').replace('G,fill,w','G,w').replace('if fill:', 'if True:'),
    chunk('edges323','ONE=', 'def count323'),
    chunk('direct327','def direct(','def direct327'),
    chunk('ordinal328','def address','def main')],{
    'order322':'min_fill','def direct(':'def compile_index(',
    'class ADD:':'class Diagram:\n    """A node selects two scaled child functions. Node zero denotes one."""',
    'f=ADD(w)':'f=Diagram(w)',
    'G={v:set(row)': '"""Use number of absent neighbor pairs, degree, then integer ID."""\n    G={v:set(row)',
    'rank={i:k':'"""Archive each bucket product before eliminating its first variable."""\n    rank={i:k',
    'N,A,f=index':'"""Decode a local rank, or compute it when a model is supplied."""\n    N,A,f=index',
    'def collect(self,pool):':'def collect(self,pool):\n        """Remap live roots including the archive. Drop temporary memo keys."""',
    'if True:\n            w.charge(\'rank\',d)\n            score=':'w.charge(\'rank\',d)\n        score=',
    'if True:affected':'affected','score=d\n        w.charge':'w.charge'})
build('ordinal_rules.py',[
    '"""Pinned observer simplifications and per-file injectivity tests."""',
    'from collections import defaultdict\nfrom migration_check import require\nfrom visit_proof import reachable',
    chunk('intern321','def reduce321','def intern'),
    chunk('ordinal328/choose328','def simplify',None),
    chunk('inject326','def rank','def study')],{
    'reduce321':'reduce_clauses','def rank':'def parity_nullity',
    'G={v:set()':'"""Reduce binary reachability and remove subsumed literals on a DAG."""\n    G={v:set()',
    'if len(c)==2:G':'if len(c)==2:\n            require(c[0]<0<c[1])\n            G',
    'R=C;fixed':'"""Return forced literals and the remaining clauses on a feasible path."""\n    R=C;fixed',
    'coeff=defaultdict':'"""Rank deficiency of optional line counts over the two-element field."""\n    coeff=defaultdict',
    'rows=[];skip':'"""Match two independently selected row streams and detect ambiguity."""\n    rows=[];skip'})

