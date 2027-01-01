"""Compare lease-reported revisions with explicit checkpoints in a disposable repo."""
import json
import os
import signal
import socket
from pathlib import Path
import subprocess
import sys
import tempfile
import time

binary = Path(sys.argv[1]).resolve(strict=True)
expected_hint = bool(int(sys.argv[2]))
target = sys.argv[3]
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
    initial = read_json('slot', 'create', target)
    assert initial['base_oid'] == base
    slot = Path(initial['path'])

    (slot / 'tracked.txt').write_text('orphan bytes\n')
    os.kill(initial['pid'],signal.SIGKILL)
    deadline = time.monotonic() + 3
    endpoint = initial['env']['VEPO_LEASE_SOCK']
    while True:
        with socket.socket(socket.AF_UNIX) as sock:
            try:
                sock.connect(endpoint)
            except (FileNotFoundError, ConnectionRefusedError):
                break
        assert time.monotonic() < deadline, 'killed fixture lease still accepts connections'
        time.sleep(0.02)

    assert (slot/'tracked.txt').read_text() == 'orphan bytes\n'
    sync = subprocess.run([binary,'slot','sync',target],cwd=repo,env=env,capture_output=True,text=True,timeout=30)
    assert sync.returncode != 0 and 'no active slot' in sync.stderr
    had_hint = str(slot) in sync.stderr
    assert had_hint == expected_hint, sync.stderr
    steps = 1
    if not had_hint:
        orphan = next(item for item in read_json('status')['unreachable_slots'] if item['delta'] == target)
        assert Path(orphan['path']) == slot
        steps += 1
    assert read_json('read',target,'tracked.txt')['delta_id'] == initial['delta_id']
    assert (slot/'tracked.txt').read_text() == 'orphan bytes\n'

    hook = subprocess.run([binary,'slot','sync','--from-hook'],cwd=repo,env=env,
                          input=json.dumps({'cwd':str(slot),'hook_event_name':'PostToolUse','tool_name':'shell'}),
                          capture_output=True,text=True,timeout=30)
    assert hook.returncode == 0 and not hook.stdout and not hook.stderr, hook
    marker = slot / '.vepo-slot-meta'
    original = marker.read_bytes()
    reclaimed = json.loads(original)
    reclaimed['delta'] = 'different-owner'
    marker.write_text(json.dumps(reclaimed))
    try:
        stale = subprocess.run([binary,'slot','sync',target],cwd=repo,env=env,capture_output=True,text=True,timeout=30)
        assert stale.returncode != 0 and str(slot) not in stale.stderr, stale
    finally:
        marker.write_bytes(original)
    replacement = read_json('slot','create',target)
    replacement_path = Path(replacement['path'])
    try:
        assert not read_json('status')['unreachable_slots']
        assert (replacement_path/'tracked.txt').read_text() == 'original\n'
        assert (slot/'tracked.txt').read_text() == 'orphan bytes\n'
        print(json.dumps({'saved_id':initial['delta_id'],'commands_to_locate_checkout':steps,'reclaimed_path_suppressed':True,'hook_quiet':True,
                          'status_found_old_path_after':False,'orphan_bytes_survived':True}))
    finally:
        cli('slot','remove',target)
