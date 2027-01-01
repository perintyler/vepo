from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
s=s[s.index('    def profiles'):s.index('    if not all(domains)')]
s=s.replace('(price, mask.bit_count(), mask << offsets[p])','(price, mask)').replace('key: trim(rows)','key: leaf(p, rows)').replace('return ()','return 0').replace('out = ((0, 1, 0),)','out = 1').replace('results.extend(join','results.append(join').replace('return join(out, trim(results))','return join(out, alternative(results))')
print(s)
