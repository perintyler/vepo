"""Write replay commands from recorded inputs. Runs no experiments."""
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
versions = {hashlib.sha256(f.read_bytes()).hexdigest(): f.name
            for f in (here / 'harness').glob('*.py') if f.name != 'workday_bench.py'}
lines = ['# Replaying individual schedules', '',
         'Select one line at a time on the appropriate remote machine. Resolve the setup in [COMMANDS.md](COMMANDS.md) first. Each command writes a new file. The btrfs row requires the existing rg fixture and temporary area on a btrfs loop mount. On the Mac, use the case-sensitive APFS image for kernel commands. No provisioning or cleanup is included here.', '']
for runner in ['linux','mac']:
    lines.extend(['## ' + runner, '', '```sh'])
    for p in sorted((here / runner).glob('*.jsonl')):
        if 'smoke' in p.stem:
            continue
        rows = [json.loads(line) for line in p.read_text().splitlines()]
        r = rows[0]
        repo = r['fixture']
        prefix = 'case.noindex/' if runner=='mac' and repo=='linux' else ''
        if p.stem == 'btrfs-rg':
            prefix = 'btrfs/'
        methods = [j['method'] for j in rows if j['n']==r['n'] and not j['iteration']]
        tasks = list(dict.fromkeys(j['n'] for j in rows))
        rounds = max(j['iteration'] for j in rows)+1
        assert len(methods)*len(tasks)*rounds == len(rows)
        assert all(j['script']==r['script'] and len(j['steps'])==len(r['steps']) for j in rows)
        flags = (' --no-prewarm' if r.get('prewarm') is False else '') + (' --execute' if r.get('execute') else '') + (' --preserve-primary' if r.get('preserve_primary') else '')
        lines.append(f"python3 -B harness/{versions[r['script']]} {repo} {prefix}{repo} --vepo repo/target/release/vepo --work {prefix}tmp --out rerun-{p.name} --tasks {' '.join(map(str,tasks))} --visits {len(r['steps'])} --rounds {rounds} --methods {' '.join(methods)}{flags}")
    lines.extend(['```',''])
(here/'REPLAY.md').write_text('\n'.join(lines))
