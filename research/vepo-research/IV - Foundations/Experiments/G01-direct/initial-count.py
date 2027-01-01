"""Read Cargo summaries separately, without pooling repeated test cases."""
from pathlib import Path
import re
base = Path(__file__).parent
for label in ['direct','focus','workspace','qa']:
    log=(base/(label+'.log')).read_text()
    rows=re.findall(r'test result: (?:ok|FAILED)\. (\d+) passed; (\d+) failed; (\d+) ignored; (\d+) measured; (\d+) filtered out',log)
    assert rows
    totals=list(map(lambda vs:sum(map(int,vs)), zip(*rows)))
    print(label,len(rows),'suites',totals,'(passed failed ignored measured filtered)')
    for name in ['capture_on_leased_runs_still_save','lease_capture_preserves_nonzero_exit_and_saves_writes',
                 'lease_capture_requires_the_same_slot_at_both_boundaries','cli_mcp_stdio_roundtrip']:
        matches = re.findall(r'^test '+name+r' \.\.\. (.*)$',log,re.M)
        if matches:
            print(name, matches)
    for test in re.findall(r'^test .* \.\.\. (?:ignored.*|FAILED)$',log,re.M):
        print(test)
