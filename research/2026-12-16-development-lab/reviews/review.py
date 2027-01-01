"""Suggest restack rereads. Pass two plain git diff files, or replay archived #50."""
import argparse
from collections import defaultdict
from difflib import unified_diff
from hashlib import sha256
from pathlib import Path
import re


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def hunks(text):
    """Pair by path and literal signed edits. Keep the complete hunk for comparison."""
    grouped = defaultdict(list)
    blobs = {}
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        file = re.fullmatch(r'diff --git a/(\S+) b/\1', lines[i])
        require(file and i+4 < len(lines), f'unsupported file header at {i+1}')
        path = file[1]
        index = re.fullmatch(r'index ([0-9a-f]+)\.\.([0-9a-f]+) (100644|100755)', lines[i+1])
        require(index and path not in blobs and lines[i+2:i+4] == ['--- a/'+path,'+++ b/'+path],
                f'need simple single-file text modifications at {i+1}')
        blobs[path] = index.groups()
        i += 4
        require(lines[i].startswith('@@ '), f'missing hunk for {path}')
        while i < len(lines) and lines[i].startswith('@@ '):
            h = re.fullmatch(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(.*)', lines[i])
            require(h, f'bad hunk at {i+1}')
            start = i
            i += 1
            while i < len(lines) and lines[i].startswith((' ', '+', '-')):
                i += 1
            body = lines[start+1:i]
            for count, prefix in [(h[2], '-'), (h[4], '+')]:
                require(sum(row[0] in (' ', prefix) for row in body) == int(count or 1),
                        f'truncated hunk at {start+1}')
            edits = tuple(row for row in body if row[0] != ' ')
            require(edits and any(row[0] == ' ' for row in body), f'need context at {start+1}')
            grouped[path, edits].append((start+1, int(h[3]), h[5], body))
    require(grouped, 'no edits')
    return grouped, blobs


def compare(before, after):
    a, old = hunks(before)
    b, new = hunks(after)
    changes = []
    matches = 0
    for key in dict.fromkeys([*a, *b]):
        path = key[0]
        if len(a[key]) != 1 or len(b[key]) != 1:
            where = [[x[0] for x in group] for group in (a[key], b[key])]
            changes.append(f'ABSTAIN {path} missing or ambiguous edits at patch lines {where}')
            continue
        matches += 1
        prev, curr = a[key][0], b[key][0]
        if prev[2:] != curr[2:]:
            changes.append(f'REOPEN {path} near +{curr[1]}{curr[2]} '
                           f'(patch lines {prev[0]} → {curr[0]})')
            changes.extend(unified_diff([prev[2], *prev[3]], [curr[2], *curr[3]],
                                        'old context', 'new context', n=1, lineterm=''))
    print(f'{matches} uniquely paired edits across {sum(map(len,a.values()))} old and '
          f'{sum(map(len,b.values()))} new hunks')
    for path in sorted(old.keys() & new.keys()):
        if old[path] != new[path]:
            print(f'CHECK broader file context {path}  {old[path]} → {new[path]}')
    for line in changes:
        print(line)
    return matches, changes


def results(log, target, names, expected='ok'):
    ids = re.findall(r'^checked tree (\w+) expected (\w+)$', log, re.M)
    require(ids == [(target,target)], 'wrong or missing checked tree')
    rows = re.findall(r'^test (\S+) \.\.\. (\S+)$', log, re.M)
    for name in names:
        require([status for test,status in rows if test == name] == [expected],
                'missing, duplicate or unexpected result for '+name)
    require(names, 'empty check inventory')


def replay():
    research = Path(__file__).resolve().parents[2]
    split = research/'2026-12-16-split-pr'
    review = research/'2026-12-16-changing-pr'
    manifest = {p:h for h,p in (s.split(maxsplit=1) for s in (split/'SHA256SUMS').read_text().splitlines())}

    def read(path):
        data = (split/path).read_bytes()
        require(sha256(data).hexdigest() == manifest.get(path), 'archive mismatch '+path)
        return data.decode()

    before, after = [read('solution/'+name+'.patch') for name in ('first','moved')]
    matches, changes = compare(before, after)
    require(matches == 21 and sum(row.startswith('REOPEN') for row in changes) == 1,
            'unexpected patch pairing')
    conflicts = re.findall(r'^CONFLICT .* in (.*)$', read('evidence/conflicts.txt'), re.M)
    require(len(conflicts)==3 and any('mac_skeleton' in path for path in conflicts),
            'recheck pool remainder')
    print('Conflicting remainder', ', '.join(conflicts))
    parent = read('heldout/parent.patch')
    for anchor in ['blob_for(&bytes)?', 'store.acquire_pub_lock()', 'commit_save(store, sp)',
                   'drop(publication)', 'pub mod source']:
        require(anchor in parent, 'missing parent context '+anchor)
        line = parent[:parent.index(anchor)].count(chr(10))+1
        print(f'parent.patch:{line}  {anchor}')
    follow = (review/'evidence/follow.txt').read_text()
    tree = re.search(r'^J simulated ([a-f0-9]{40})$', follow, re.M)[1]
    first = re.search(r'^first (\w+) ', read('evidence/split.txt'), re.M)[1]
    ctrl = re.search(r'^parent plus unchanged test file (\w+)$', read('evidence/control.txt'), re.M)[1]
    for cell, patch, sha in [('split',before,first),('move',after,tree)]:
        require(f'first {sha} {sha256(patch.encode()).hexdigest()}' in read('evidence/'+cell+'.txt'),
                'patch to tree mapping differs')
    switches = re.findall(r'^\+fn (switch_reconciliation_\w+)\(', before, re.M)
    pub = ['workspace_publication::'+n for n in re.findall(r'^\+fn (\w+)\(\) \{',
           (review/'inputs/CU.patch').read_text(), re.M)]
    require(len(set(switches))==3 and len(set(pub))==7, 'unexpected tests')
    for cell, sha, names, expected in [('control',ctrl,switches,'FAILED'),
                                      ('first',first,switches,'ok'),('moved',tree,switches+pub,'ok')]:
        log = read('evidence/'+cell+'.log')
        require('DONE '+cell in log, 'incomplete log')
        results(log, sha, names, expected)
        print(f'{cell} {sha}  {len(names)} named checks {expected}')
    print('''
Reviewer suggestions for the archived trees only
FIX EVIDENCE   Same-byte file/link switch. Inspect the type assertions once.
REOPEN         Check blob guard lifetime across link refusal and commit_save.
DEFERRED       Keep the conflicting pool writer separate. No combined result.
EVIDENCE ONLY  J has the recorded 3 switch and 7 publication passes.
               Inspect their coverage. A joint raw-link and GC case remains open.
ABSTAIN        No approval, merge or release decision follows.''')
    other = (research/'2026-12-16-slot-correctness/pr50.log').read_text()
    _, marker, case = other.partition('FAIL: test_verify_preserved_mtime_isolation ')
    require(marker, 'counterexample absent')
    require('verify beta reported passed (exit 0, expected 41)' in case
            and "-  'src/task.txt': ['file', '656469740a']" in case
            and "+  'src/task.txt': ['file', '626173650a']" in case, 'counterexample drift')
    print('Separate earlier build, identical intended trees. Reject the pass on observed edit vs expected base.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('patches', nargs='*', type=Path)
    args = parser.parse_args()
    try:
        print('Advisory only. Local patch context cannot establish semantic equivalence.')
        if not args.patches:
            replay()
        elif len(args.patches)==2:
            compare(*(p.read_bytes().decode() for p in args.patches))
        else:
            parser.error('supply both old and new patches')
    except (OSError, ValueError, TypeError) as exc:
        parser.exit(2, 'ABSTAIN '+str(exc)+'\n')
