"""Compare lease-reported revisions with explicit checkpoints in a disposable repo."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve(strict=True)
import signal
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

    (slot / 'tracked.txt').write_text('orphan bytes\n')
    os.kill(initial['pid'],signal.SIGKILL)
    orphan = next(item for item in read_json('status')['unreachable_slots'] if item['delta'] == 'work')
    assert Path(orphan['path']) == slot
    assert (slot/'tracked.txt').read_text() == 'orphan bytes\n'
    first = subprocess.run([binary,'slot','sync','work'],cwd=repo,env=env,capture_output=True,text=True)
    assert first.returncode != 0 and 'no active slot' in first.stderr
    replacement = read_json('slot','create','work')
    replacement_path = Path(replacement['path'])
    try:
        assert not read_json('status')['unreachable_slots']
        assert (replacement_path/'tracked.txt').read_text() == 'original\n'
        assert (slot/'tracked.txt').read_text() == 'orphan bytes\n'
        print(json.dumps({'saved_id':initial['delta_id'],'status_found_old_path_before':True,
                          'status_found_old_path_after':False,'orphan_bytes_survived':True}))
    finally:
        cli('slot','remove','work')
