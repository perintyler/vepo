from pathlib import Path
s=Path('prior.py').read_text()
start=s.index('    def profiles')
end=s.index('    if not all(domains)')
body=s[start:end]
body=body.replace('(price, mask.bit_count(), mask << offsets[p])','(price, mask)').replace('key: trim(rows)','key: leaf(p, rows)').replace('return ()','return empty').replace('out = ((0, 1, 0),)','out = unit').replace('results.extend(join','results.append(join').replace('return join(out, trim(results))','return join(out, alternative(results))')
i=s.index('def _volume')
old=s[i:start]
charge=old[old.index('    def charge'):old.index('    def trim')]
old=old.replace(charge,'').replace('charge("','_charge(work, "')
old+="""
    def leaf(p, rows):
        return trim((c, m.bit_count(), m << offsets[p]) for c, m in rows)

    def alternative(children):
        return trim(row for child in children for row in child)

    front = _decompose(domains, boxes, costs, work, (), ((0, 1, 0),),
                       leaf, join, alternative)
    return tuple((c, v, tuple((m >> offsets[p]) & d for p, d in enumerate(domains)))
                 for c, v, m in front)
"""
import textwrap
front=s[:i]+textwrap.dedent(charge).replace('def charge(key','def _charge(work, key')+'\n'
front+='def _decompose(domains, boxes, costs, work, empty, unit, leaf, join, alternative):\n'
front+='    """Evaluate a shared decomposition with caller-supplied leaf, AND and OR rules."""\n'
front+=body.replace('charge("','_charge(work, "')
front+="""
    if not all(domains):
        return empty
    try:
        result = solve(tuple(enumerate(domains)), tuple(sorted(boxes)))
        work["cache_hits"] = solve.cache_info().hits
        return result
    finally:
        solve.cache_clear()


"""
Path('products.py').write_text((front+old).replace('\n\n\n    ','\n\n    '))
