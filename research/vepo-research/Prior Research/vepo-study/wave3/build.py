from pathlib import Path
r=Path(__file__).resolve().parent
names=['select','rank','distances','top_five','opposite','pairs','best_at_distance','moments']
s='''"""Queries over a single frontier.layers result with signed integer weights.

Only passing paths contribute. Bit i has value 1 << i. The mask order is
numeric and ties in utility go to the lowest mask. See README.md for domains.
"""
'''
for k,name in zip('EFGHIJKL',names):
    src=(r/'scored/w3a1'/(k+'.py')).read_text()
    body=src.split('    initial, graph = layers(n, factors)\n')[1]
    params=['compiled']
    if 'weights' in body:params.append('weights')
    if 'origin' in body:params.append('index' if k=='E' else 'origin')
    if k=='E': body=body.replace('rank = origin','rank = index')
    s+='\n\ndef '+name+'('+', '.join(params)+'):\n    initial, graph = compiled\n    n = len(graph)\n'+body.rstrip()+'\n'
(r/'product/queries.py').write_text(s)
# Factor the two identical prefix computations and keep their result read-only.
start=s.index('    prefix_counts = ')
end=s.index('    rank = index')
block=s[start:end]
assert s.count(block)==2
s=s.replace(block,'    prefix_counts = passing_prefixes(compiled)\n\n')
s=s.replace('def select(compiled, index):','''from types import MappingProxyType


def passing_prefixes(compiled):
    """Immutable counts on each side of every cut, including the empty prefix."""
    initial, graph = compiled
'''+block.replace('[{0: 1}]','[{0: 1} if initial == "P" else {}]')+'''    return tuple(map(MappingProxyType, prefix_counts))


def select(compiled, index):
    return _select(compiled, passing_prefixes(compiled), index)


def _select(compiled, prefix_counts, index):''')
s=s.replace('    prefix_counts = passing_prefixes(compiled)\n\n    rank = index','    rank = index')
for f in ['moments','top_five']:
    i=s.index('    n = len(graph)\n',s.index('def '+f))
    s=s[:i]+s[i+len('    n = len(graph)\n'):]
s=s.replace('"""\n\n\nfrom types','"""\nfrom types')
(r/'product/queries.py').write_text(s)
