from rerun874 import *
first=None
for r in map(json.loads,(E/'panel.log').read_text().splitlines()):
    if 'unknown' not in r:
        values=[r[t] for t in ('volume','rank','active','target','lo','hi')]
        if first:assert first==values
        first=values
    print(r['delay'],r['sign'],r['test'],r.get('unknown','ok'),[(b['fill'],b.get('keys'),b.get('coefficients')) for b in r['build']],
          [(r.get(d,{}).get('coefficients'),r.get(d,{}).get('pairs')) for d in ['forward','reverse']],r.get('target'))
