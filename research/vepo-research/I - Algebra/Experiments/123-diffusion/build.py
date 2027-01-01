from pathlib import Path
p=Path(__file__).parent
s=(p/'mb.py').read_text().replace('from operator import itemgetter','from math import prod\nfrom collections import Counter\nfrom dataclasses import dataclass\nfrom backbone import _products')
(p/'minibucket.py').write_text('"""Bounded factor elimination with an exact search over the remaining jobs."""\n\n'+s)
