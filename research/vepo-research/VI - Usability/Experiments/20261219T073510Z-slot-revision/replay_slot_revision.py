"""Compare lease-reported revisions with explicit checkpoints in a disposable repo."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve(strict=True)
expected_stale = int(sys.argv[2])
with tempfile.TemporaryDirectory(prefix='vepo-slot-revision-') as directory:
    root = Path(directory)
    repo = root / 'repo'
    repo.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith('VEPO_')}
    env.update(VEPO_DATA_DIR=str(root / 'events'),
               VEPO_SKELETON_DIR=str(root / 'skeletons'),
               VEPO_LEASE_AUTOSAVE_SECS='0',
               GIT_AUTHOR_NAME='Fixture', GIT_AUTHOR_EMAIL='fixture@example.test',
               GIT_COMMITTER_NAME='Fixture', GIT_COMMITTER_EMAIL='fixture@example.test')

    def run(*command, input_text=None):
        result = subprocess.run(command, cwd=repo, env=env, input=input_text, capture_output=True,
                                text=True, timeout=30)
        if result.returncode:
            raise RuntimeError(result.stderr.strip())
        return result.stdout.strip()

    def cli(*args):
        return run(binary, *args)

    def read_json(*args):
        return json.loads(cli(*args, '--json'))

    def commit(message, parent=None):
        run('git', 'add', '.')
        tree = run('git', 'write-tree')
        args = ('-p', parent) if parent else ()
        oid = run('git', 'commit-tree', tree, *args, input_text=message)
        run('git', 'update-ref', 'refs/heads/main', oid)
        return oid

    run('git', 'init', '-q', '-b', 'main')
    (repo / 'tracked.txt').write_text('original\n')
    base = commit('initial fixture\n')
    cli('init')
    initial = read_json('slot', 'create', 'work')
    assert initial['base_oid'] == base
    slot = Path(initial['path'])

    def reports():
        reused = read_json('slot', 'create', 'work')
        assert reused['reused'] and reused['pid'] == initial['pid']
        listed = next(item for item in read_json('slot', 'ls') if item['delta'] == 'work')
        assert listed['pid'] == initial['pid']
        return [reused, listed]

    try:
        (slot / 'tracked.txt').write_text('local checkpoint\n')
        saved = read_json('slot', 'sync', 'work')['delta_id']
        assert saved != initial['delta_id']
        assert read_json('read', saved, 'tracked.txt')['content'] == 'local checkpoint\n'
        after_disk = reports()

        cli('edit', 'work', 'tracked.txt', '--replace', 'local checkpoint', '--with', 'external')
        external = read_json('read', 'work', 'tracked.txt')['delta_id']
        assert external != saved
        assert (slot / 'tracked.txt').read_text() == 'local checkpoint\n'
        before_sync = reports()
        assert all(report['delta_id'] != external for report in before_sync)
        assert read_json('slot', 'sync', 'work')['delta_id'] == external
        assert (slot / 'tracked.txt').read_text() == 'external\n'
        after_sync = reports()

        comparisons = [(after_disk, saved, base), (before_sync, saved, base),
                       (after_sync, external, base)]
        stale = sum(report['delta_id'] != wanted or report['base_oid'] != oid
                    for entries, wanted, oid in comparisons for report in entries)
        print(json.dumps({'build': cli('--version'), 'binary': str(binary), 'reports_checked': 6, 'stale': stale}))
        assert stale == expected_stale
    finally:
        cli('slot', 'remove', 'work')
