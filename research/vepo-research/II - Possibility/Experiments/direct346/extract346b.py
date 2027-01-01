import ast
from pathlib import Path
here=Path(__file__).parent
class Require(ast.NodeTransformer):
    def visit_Assert(self,node):
        return ast.Expr(ast.Call(ast.Name('require',ast.Load()),[node.test],[]))
def extract(src,a,b=None):
    text=(here.parent/('router344' if src=='masks344' else src)/(src+'.py')).read_text()
    text=text[text.index(a):text.index(b)if b else None]
    return text
def format_code(s):
    t=Require().visit(ast.parse(s))
    return '\n\n\n'.join(ast.unparse(node)for node in t.body)+'\n'
raw=extract('merge334','def condense','def attempt')+extract('convex336','def closure','def run')
raw=raw.replace('G,rows=condense(G,{v:{v}for v in G},L,w)', 'initial=condense(G,{v:{v}for v in G},L,w)\n    if initial is None:return None\n    G,rows=initial')
raw=raw.replace('def hull(S,up,dn):return set.union(*(up[x]for x in S))&set.union(*(dn[x]for x in S))','')
raw=raw.replace('bad,variant,w','bad,w').replace('for f in (bad[::-1]if variant&2 else bad):','for f in bad:').replace('            if variant&1:order.reverse()','')
for k,doc in [('condense','Merge strongly connected components and reject excess file load.'),('tie','Attempt all-or-nothing ties for each file, retaining rejected file IDs.'),('partial','Contract a subset only when its entire order interval fits.'),('closure','Compute the two reflexive reachability maps on the condensation DAG.'),('pack','Add ready components while their combined file sets fit the batch.')]:
    i=raw.index('\n',raw.index('def '+k+'('))
    raw=raw[:i]+'\n    """'+doc+'"""'+raw[i:]
(here/'splice_pack.py').write_text('''"""Optional cost reduction for an already feasible precedence order."""

from collections import Counter, defaultdict

from migration_check import require
from splice_proof import files
from visit_proof import components


'''+format_code(raw))
raw=extract('masks344','def library')+extract('router344','def splice','def reorder')
for k,doc in [('splice','Advance one end at a time. Concatenate the two arms around the final jump.'),('library','Add cheap whole-file moves to the proved groups and all singletons.'),('block','Bits for moves that lose every old witness without adding any new one.')]:
    i=raw.index('\n',raw.index('def '+k+'('))
    raw=raw[:i]+'\n    """'+doc+'"""'+raw[i:]
(here/'steps346.txt').write_text(format_code(raw))
