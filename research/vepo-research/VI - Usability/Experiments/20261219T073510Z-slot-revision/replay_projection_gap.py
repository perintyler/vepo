"""Compare lease-reported revisions with explicit checkpoints in a disposable repo."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve(strict=True)
expected_projection_flag = bool(int(sys.argv[2]))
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
    (repo / 'outside.txt').write_text('old outside\n')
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
        cli('edit', 'work', 'outside.txt', '--replace', 'old outside', '--with', 'new outside')
        (slot / 'tracked.txt').write_text('local checkpoint\n')
        cli('lease', 'checkpoint', 'work')
        saved = read_json('read', 'work', 'outside.txt')['delta_id']
        assert read_json('read', saved, 'tracked.txt')['content'] == 'local checkpoint\n'
        assert read_json('read', saved, 'outside.txt')['content'] == 'new outside\n'
        assert (slot / 'outside.txt').read_text() == 'old outside\n'
        before = reports()
        assert all(report['delta_id'] == saved for report in before)
        assert all(('projected_delta_id' in report) == expected_projection_flag for report in before)
        assert all(report.get('projected_delta_id') is None for report in before)
        assert read_json('slot','sync','work')['delta_id'] == saved
        assert (slot / 'outside.txt').read_text() == 'new outside\n'
        after = reports()
        expected = saved if expected_projection_flag else None
        assert all(report.get('projected_delta_id') == expected for report in after)
        print(json.dumps({'build':cli('--version'), 'merged_id':saved,
                          'before_disk':'old outside', 'after_disk':'new outside',
                          'before_projection':before[0].get('projected_delta_id','absent'),
                          'after_projection':after[0].get('projected_delta_id','absent')}))
    finally:
        cli('slot', 'remove', 'work')
