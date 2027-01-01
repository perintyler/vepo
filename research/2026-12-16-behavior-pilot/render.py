"""Build an offline review from verified records. Does not run candidate code."""
from audit import audit, ROOT
import json
data=audit()
data['probe']=(ROOT/'probe.py').read_text()
for name in ['review-before','review-after']:
    data[name]=json.loads((ROOT/(name+'.json')).read_text())
text=(ROOT/'template.html').read_text()
(ROOT/'review.html').write_text(text.replace('/*EVIDENCE*/',json.dumps(data,separators=(',',':')).replace('<',r'\u003c')))
