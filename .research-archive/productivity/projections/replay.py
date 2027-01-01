#!/usr/bin/env python3
"""Replay the fixed six-author projection forecast in a disposable Vepo store.

`evidence.json` was recorded at d6036f20, when one unreadable path made its
whole input unavailable without a `files` array. Later builds keep readable
siblings and list every requested path of such an input. This replay accepts
both shapes, but the counts and error strings of multi-path unavailable
requests (the fixed eleven-path control) differ from the archived evidence.
"""

import argparse
from collections import Counter
from contextlib import closing
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import tempfile


SOURCES = {
    'watch': '1b9711a9a5ea4e3bb3d10b47e5f094c3e56680cce396491c661a1b7cfeec8342',
    'plan': '28bcf73434e4f7433ba1e0e26dec6d288581217fa572c4f6b4d83d1c3e2f742b',
    'restart': '014d838e7c02b8023c2c15b0f5064d9eb7265d7b6a910ab081312ba88fbf31b0',
    'virtual': '1aa2deb5abcdc5454f4171590f5cfe51779fedc5f263b2b02e88de671348d190',
    'docs': 'b1ae23b6f652e385dd740b181c6129af19a7f67ea43f5db826b50362f2cf7391',
    'handoff': '860e307da56c3e9f06402c36ccc5bee463686de76e5795ec09e93e6a1f482ca8',
    'seed': 'd6a97dc2a53475b3985c119ccbe2eabadd140c2e5d5ff311909add03e2fb83f9',
}
AUTHORS = tuple(name for name in SOURCES if name != 'seed')
BASE = 'cbf4767e8b8402f18a547b2fde29ab2224f0f315'
PROBE_PATH = 'README.md'


def run(argv, **kwargs):
    result = subprocess.run(argv, capture_output=True, text=True, **kwargs)
    if result.returncode:
        raise RuntimeError(f'{argv} exited {result.returncode}\n{result.stdout}\n{result.stderr}')
    return result.stdout


def db(repo):
    path = repo / '.vepo' / 'vepo.db'
    return closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True))


def snapshot(source, target):
    # Clone Git without checking out files. Copy CAS bodies rather than allowing
    # writes to share the source directory, and use SQLite's online backup API.
    run(['git', 'clone', '--shared', '--no-checkout', str(source), str(target)])
    meta = source / '.vepo-slot-meta'
    if meta.exists():
        source = Path(json.loads(meta.read_text())['repo_root'])
    target_store = target / '.vepo'
    target_store.mkdir()
    with db(source) as original, closing(sqlite3.connect(target_store / 'vepo.db')) as copied:
        original.backup(copied)
    shutil.copytree(source / '.vepo' / 'objects', target_store / 'objects')


def selected_manifests(repo, call):
    manifests = {}
    with db(repo) as connection:
        seen = set()
        for name, pin in SOURCES.items():
            base, conflicts = connection.execute(
                'SELECT base_json, conflicts_json FROM deltas WHERE id=?', (pin,)
            ).fetchone()
            assert json.loads(base)['git_oid'] == BASE and conflicts == '[]'
            if name != 'seed':
                ancestors = connection.execute('''
                    WITH RECURSIVE ancestors(id) AS (
                        SELECT ? UNION
                        SELECT parent_id FROM delta_parents JOIN ancestors
                        ON delta_parents.delta_id = ancestors.id
                    )
                    SELECT id FROM deltas JOIN ancestors USING (id)
                    WHERE ops_json != '[]' OR conflicts_json != '[]'
                ''', (pin,))
                changed = {row[0] for row in ancestors}
                assert not seen.intersection(changed), f'{name}: shared edited ancestry'
                seen.update(changed)
            stat = call('diff', '--stat', pin)
            paths = set(re.findall(r'^  (\S+)\s+\| \d+ op\(s\)$', stat, re.M))
            assert (name == 'seed') == (not paths)
            manifests[name] = sorted(paths)
    paths = [path for paths in manifests.values() for path in paths]
    assert len(set(paths)) == len(paths)
    for path in paths:
        assert not any(other.startswith(path + '/') for other in paths)
    return manifests


def read(call, pin, path):
    data = json.loads(call('read', '--json', pin, path))
    assert re.fullmatch(r'[a-f0-9]{64}', data['delta_id']) and data['path'] == path
    if re.fullmatch(r'[a-f0-9]{12,64}', pin):
        assert data['delta_id'].startswith(pin)
    return data


def compose(call, pins):
    outcome = call('compose', *pins)
    match = re.match(r'Composed -> ([a-f0-9]+) \(\d+ ops, (\d+) conflicts\)\n', outcome)
    assert match, outcome
    return read(call, match.group(1), PROBE_PATH)['delta_id'], int(match.group(2))


def syntax(base, queries):
    queries = list(queries)
    raw = run(base + ['syntax', '--stream'], input=''.join(
        json.dumps({'deltas': [pin], 'paths': paths}) + '\n' for pin, paths in queries
    ))
    answers = [json.loads(line) for line in raw.splitlines()]
    assert len(answers) == len(queries)
    reports = []
    for (pin, paths), answer in zip(queries, answers):
        assert answer['report']['tool'] == 'tree-sitter', answer
        report, = answer['report']['results']
        assert report['delta_id'] == pin and report['draft'] is None
        if report['status'] == 'unavailable':
            assert report['error']
        else:
            assert [file['path'] for file in report['files']] == paths
            assert report['status'] in ('clean', 'parse_error')
        reports.append(report)
    return reports, {
        'requests': len(queries),
        'requested_file_occurrences': sum(len(paths) for _, paths in queries),
        'available_file_diagnostics': sum('error' not in file for report in reports
                                          for file in report.get('files', [])),
        'unavailable_reports': sum(report['status'] == 'unavailable' for report in reports),
        'parses': sum(answer['parses'] for answer in answers),
        'parser_pool_creations': sum(answer['pools_created'] for answer in answers),
    }


def crossing_fixture(base, call, git_base):
    path = 'examples/integration/watch.py'
    # Unique neutral lines separate the four edited lines for diff3.
    text = ''.join(f'{letter} = 1\n' + ''.join(
        f'# gap {letter} {index}\n' for index in range(16)
    ) for letter in 'abcd')
    variants = {
        'double': text.replace('a = 1', 'a = """open').replace('c = 1', 'c = close"""'),
        'single': text.replace('b = 1', "b = '''open").replace('d = 1', "d = close'''"),
    }
    fixture = 'projection-crossing-' + git_base[:8]
    call('new', fixture, '--base', git_base)
    call('edit', fixture, path, '--stdin', input=text)
    seed = read(call, fixture, path)['delta_id']
    pins = []
    for side, source in variants.items():
        name = fixture + '-' + side
        call('fork', seed, name)
        call('edit', name, path, '--stdin', input=source)
        pins.append(read(call, name, path)['delta_id'])
    merged, conflicts = compose(call, pins)
    results, work = syntax(base, [(pin, [path]) for pin in [seed, *pins, merged]])
    expected = 'unavailable' if git_base == BASE else 'parse_error'
    statuses = [result['status'] for result in results]
    assert statuses == ['clean', 'clean', 'clean', expected], statuses
    assert conflicts == int(git_base == BASE)
    if not conflicts:
        novel = read(call, merged, path)['content']
        assert novel not in [text, *variants.values()]
    return {'path': path, 'git_base': git_base, 'seed': seed, 'authors': pins, 'composition': merged,
            'conflicts': conflicts, 'statuses': statuses, 'outcome': results[-1], 'work': work}


def experiment(exe, fixture):
    command = [str(exe), '--repo', str(fixture)]
    invocation = Counter()

    def call(*args, **kwargs):
        invocation[args[0]] += 1
        return run(command + list(args), **kwargs)

    by_author = selected_manifests(fixture, call)
    owner = {path: name for name, paths in by_author.items() for path in paths
             if Path(path).suffix in {'.rs', '.py'}}
    paths = sorted(owner)
    rust = [path for path in paths if path.endswith('.rs')]
    python = [path for path in paths if path.endswith('.py')]
    assert (len(rust), len(python)) == (9, 2)
    owned = {name: [path for path in paths if owner[path] == name] for name in AUTHORS}
    groups = [rust, *([path] for path in python)]
    probes = [('seed', group) for group in groups]
    probes += [(name, seq) for name, seq in owned.items() if seq]

    def project(groups, reports):
        result = {}
        for group, report in zip(groups, reports):
            if report['status'] == 'unavailable':
                path, = group
                result[path] = {'path': path, 'unavailable': report['error']}
            else:
                result.update({item['path']: item for item in report['files']})
        return result

    inputs, training_work = syntax(command, [(SOURCES[name], seq) for name, seq in probes])
    seen = {name: {} for name in SOURCES}
    for (name, group), report in zip(probes, inputs):
        seen[name].update(project([group], [report]))
    choices = [subset for size in range(len(AUTHORS) + 1) for subset in combinations(AUTHORS, size)]
    forecasts = {
        subset: {path: seen[owner[path] if owner[path] in subset else 'seed'][path] for path in paths}
        for subset in choices
    }
    print(json.dumps({'phase': 'frozen_projection', 'work': training_work}, sort_keys=True), flush=True)

    pins = []
    for subset in choices:
        if len(subset) < 2:
            pins.append(SOURCES[subset[0] if subset else 'seed'])
        else:
            pin, conflicts = compose(call, [SOURCES[name] for name in subset])
            assert conflicts == 0, (subset, pin)
            pins.append(pin)
    reports, audit_work = syntax(command, [(pin, group) for pin in pins for group in groups])
    observed = []
    for index, subset in enumerate(choices):
        start = index * len(groups)
        files = project(groups, reports[start:start + len(groups)])
        assert forecasts[subset] == files, (subset, files)
        observed.append(files)
    issues = Counter(path for result in observed for path, file in result.items()
                     if file.get('issue') is not None)
    available = sum(all('unavailable' not in file for file in result.values()) for result in observed)
    assert available == 16
    fixed, fixed_work = syntax(command, [(pins[0], paths), (pins[-1], paths)])
    assert fixed[0]['status'] == 'unavailable'
    assert fixed[1]['status'] != 'unavailable'
    print(json.dumps({'phase': 'independent_audit', 'work': audit_work, 'issues': issues},
                     sort_keys=True), flush=True)

    # Check actual file bytes (read --json gives lossless UTF-8) and mode
    # separately for the full candidate. Every other subset still gets syntax.
    for path in paths:
        merged_file = read(call, pins[-1], path)
        expected = read(call, SOURCES[owner[path]], path)
        assert merged_file['content'].encode() == expected['content'].encode(), path
        assert merged_file['executable'] == expected['executable'], path
    main_calls = dict(invocation)
    controls = [crossing_fixture(command, call, git_base) for git_base in
                (BASE, '68ced4d352457ef5aaa01f86e7adf314d6c07bf2')]
    catalog = {}
    observations = []
    for subset, pin, files in zip(choices, pins, observed):
        indexes = []
        for path in paths:
            file = files[path]
            key = json.dumps(file, sort_keys=True)
            if key not in catalog:
                catalog[key] = len(catalog)
            indexes.append(catalog[key])
        observations.append({'subset': subset, 'revision': pin, 'file_indices': indexes})
    return {
        'schema': 1,
        'base': BASE,
        'author_deltas': SOURCES,
        'runner_sha256': hashlib.sha256(exe.read_bytes()).hexdigest(),
        'manifests': by_author,
        'paths': paths,
        'inference': {'manifest_cli_calls': main_calls['diff'], 'syntax': training_work,
                      'projections': len(choices), 'projected_file_occurrences': len(paths) * len(choices),
                      'compose_calls': 0},
        'independent_audit': {'cli_calls': {'compose': main_calls['compose'], 'read': main_calls['read']},
                              'syntax': audit_work, 'held_out': 57, 'source_and_mode_comparisons': len(paths),
                              'agreement': len(observed), 'fully_available': available,
                              'parse_issue_occurrences': dict(issues)},
        'fixed_request_control': {'work': fixed_work, 'statuses': [r['status'] for r in fixed]},
        'file_outcomes': [json.loads(key) for key in catalog],
        'observations': observations,
        'scope_controls': controls,
        'scope_control_cli_calls': dict(invocation - Counter(main_calls)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vepo', type=Path, required=True)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--scratch', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='projection-', dir=args.scratch) as directory:
        fixture = Path(directory) / 'repo'
        snapshot(args.repo.resolve(), fixture)
        result = experiment(args.vepo.resolve(), fixture)
        args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
        print(json.dumps({key: result[key] for key in ('inference', 'independent_audit', 'scope_controls')},
                         sort_keys=True))


if __name__ == '__main__':
    main()
