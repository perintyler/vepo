from checks import summary
from analysis import score
from width import widths
from costs import ledger
from pins import *
def run():
    stats=summary()
    assert stats['direct']['fail']==0 and stats['direct']['pass']>900
    assert stats['filtered']['pass']==1 and stats['filtered']['fail']==0
    assert 'check passed in' in (root/'selector.full').read_text() and '[vepo check] passed' in (root/'selector.check').read_text()
    assert 'git_changed_paths_keep_control_characters_inside_filenames ... ok' in (root/'selector.check').read_text()
    costs=ledger()
    save('ledger',costs)
    save('checks',stats)
    assert json.loads(json.dumps(score()))==read('results') and widths()==read('width')
    d=stats['direct']
    path=base/'REPORT.md'
    earlier=path.read_text().split('## Final gates')[0].rstrip()
    extra=f"""
## Final gates

The direct full-workspace run used a fresh Git archive of 2aafa86, the Slot's warm Cargo target, offline Cargo, CHECK_ALL=1 and scripts/check.sh. Formatting and Clippy passed. Rust tests reported {d['pass']} passes, {d['fail']} failures and {d['ignored']} ignored. The standalone Vepo check passed formatting, all selected Clippy targets and the new Rust regression using a test-name filter. See selector.full and selector.check.

The unfiltered private Vepo check on the maintenance combination passed formatting and Clippy but stopped on three lease-capture tests. Two reported sandbox_apply denial and one expected a missing file. The same three failed previously on the independent syntax line. All 23 lease-capture tests passed directly on the standalone export. The nested run remains red. Cargo warned that the host lockfile differs in private checkouts. Hosted CI and native Linux execution remain unverified.

The four disjoint lines composed in 24 orders without conflicts. We read all 78 affected files on each order and compared bytes and modes with the individual local exports. One combination passed 135 Python tests under vepo run --no-capture. These results do not establish behavioral equivalence for arbitrary merge orders. No combined Rust release was created.

## Final usage snapshot

At {costs['through']}, the last wave alone accounted for {costs['waves'][-1]['raw']:,} raw and {costs['waves'][-1]['net']:,} uncached input plus output tokens. The study ledger includes {costs['children']} child records and one coordinator across successive measurement intervals. It records {costs['raw']:,} raw tokens, including cache hits, and {costs['net']:,} uncached input plus output tokens, of which {costs['coordinator']:,} went to the coordinator. The snapshot begins at 01:33:20 UTC on December 19. It includes previous packaging, failed alternatives and retries captured in these intervals. Final packaging and later messages are outside the snapshot.
"""
    path.write_text(earlier+'\n'+extra)
    print(stats,costs['through'],costs['net'])
if __name__=='__main__':run()
