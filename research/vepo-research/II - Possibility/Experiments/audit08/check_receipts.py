from pathlib import Path
import re,json
root=Path(__file__).resolve().parent.parent/'gates02'
ids=['b24870847a048fcb95fd0b3ae4581b6907d37e362991baccae028b8c090194f5','c79b78c288302b3704439df8ea4c6734a1cd63fc8156aa15ddedcca960e8c7ae']
status=dict(line.split() for line in (root/'status').read_text().splitlines())
for rev in ids:
    log=(root/(rev+'.log')).read_text()
    steps=re.findall(r'^==> (.*)',log,re.M)
    binaries=re.findall(r'Running (\S+)',log)
    summaries=re.findall(r'test result: (ok|FAILED)\. (\d+) passed; (\d+) failed; (\d+) ignored; (\d+) measured; (\d+) filtered out;',log)
    totals=[sum(int(x[j]) for x in summaries) for j in range(1,6)]
    failures=re.findall(r'^test (\S+) \.\.\. FAILED',log,re.M)
    print(json.dumps(dict(revision=rev,exit=status[rev],steps=steps,binaries=binaries,
                          summaries=summaries,totals=totals,failed=failures,
                          sandbox_denials=log.count('sandbox_apply: Operation not permitted'),
                          not_found=log.count('kind: NotFound'))))
