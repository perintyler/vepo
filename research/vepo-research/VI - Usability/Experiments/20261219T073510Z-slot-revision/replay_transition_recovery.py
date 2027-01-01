"""Compare lease-reported revisions with explicit checkpoints in a disposable repo."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve(strict=True)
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
    env.update(VEPO_TEST_HOOKS='1',VEPO_TEST_CRASH_SYNC_AFTER='1')
    initial = read_json('slot', 'create', 'work')
    assert initial['base_oid'] == base
    slot = Path(initial['path'])

    changes = {'tracked.txt': ('original', 'updated tracked'),
               'outside.txt': ('old outside', 'updated outside')}
    for path, (old, new) in changes.items():
        cli('edit', 'work', path, '--replace', old, '--with', new)
    revision = read_json('read','work','tracked.txt')['delta_id']
    interrupted = subprocess.run([binary,'slot','sync','work'],cwd=repo,env=env,
                                 capture_output=True,text=True,timeout=30)
    assert interrupted.returncode != 0
    installed = [path for path, (_, new) in changes.items()
                 if (slot/path).read_text() == new+'\n']
    assert len(installed) == 1
    env.pop('VEPO_TEST_CRASH_SYNC_AFTER')
    env.pop('VEPO_TEST_HOOKS')
    restarted = read_json('slot','create','work')
    try:
        assert restarted['projected_delta_id'] == restarted['delta_id'] == revision
        assert next(x for x in read_json('slot','ls') if x['delta']=='work')['projected_delta_id'] == revision
        for path, (_, new) in changes.items():
            assert (Path(restarted['path'])/path).read_text() == new+'\n'
        print(json.dumps({'partial_paths_before_restart':len(installed),'paths_after_restart':len(changes),
                          'named_id':revision,'projected_id':restarted['projected_delta_id']}))
    finally:
        cli('slot','remove','work')
