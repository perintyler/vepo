"""Project one return expression from the trusted fixtures. No external code input."""
import ast
import sys
from fixtures import BEFORE, CHANGE, ITEMS, REWRITE, TARGET


def run(source):
    env = {}
    exec(source, env)
    return [env['quote'](n) for n in ITEMS]


def signature(source, field):
    return [row[field] for row in run(source)]


def functions(source):
    return {fn.name: fn for fn in ast.parse(source).body}


def project(field, target=TARGET, rewrite=REWRITE):
    wanted = signature(CHANGE, field)
    base = signature(BEFORE, field)
    if wanted == base:
        raise ValueError(f'{field} has no change')
    if signature(target, field) != base:
        raise ValueError(f'destination changed {field}')

    # All fixture functions are pure f(n) with a single return statement.
    donor = functions(rewrite)
    matches = {}
    for name, fn in donor.items():
        expr = fn.body[0].value
        parts = expr.elts if isinstance(expr, ast.Tuple) else [expr]
        for i, part in enumerate(parts):
            src = rewrite + '\ndef quote(n): return ' + ast.unparse(part)
            if run(src) == wanted:
                label = f'{name}[{i}]' if isinstance(expr, ast.Tuple) else name
                matches[label] = part
    if len(matches) != 1:
        raise ValueError(f'{field} matches {list(matches)}')
    (origin, expr), = matches.items()

    # Only direct calls to leaf helpers occur in this fixture.
    dest = functions(target)
    for call in (node for node in ast.walk(expr) if isinstance(node, ast.Call)):
        fn = donor[call.func.id]
        if any(isinstance(node, ast.Call) for node in ast.walk(fn)):
            raise ValueError('nested dependency')
        name = fn.name
        while name in dest and ast.unparse(dest[name].body) != ast.unparse(fn.body):
            name = 'slice_' + name
        call.func.id = name
        fn.name = name
        dest[name] = fn

    quote = dest.pop('quote')
    output = quote.body[0].value
    output.values[[key.value for key in output.keys].index(field)] = expr
    result = '\n\n'.join(map(ast.unparse, [*dest.values(), quote])) + '\n'
    expected = [dict(row, **{field: value}) for row, value in zip(run(target), wanted)]
    if run(result) != expected:
        raise ValueError('projection failed destination contract')
    return origin, result


def verify():
    origin, selected = project('fee')
    print(f'fee <- {origin}   points preserved on destination')
    print(selected)
    rest, replayed = project('points', selected)
    _, reverse = project('fee', project('points')[1])
    assert run(replayed) == run(reverse) == run(CHANGE)
    assert replayed == reverse and replayed.count('def slice_level(') == 1
    print(f'points <- {rest}   replay in either order, shared helper once')
    print(replayed)

    print('items    destination    selected    replay    duplicate fee    no helper import')
    broken = (ast.unparse(functions(TARGET)['level']) + '\n' +
              ast.unparse(functions(selected)['quote']).replace('slice_level', 'level'))
    duplicate = REWRITE + '\ndef quote(n): return fee(n)'
    for n, old, new, both, decoy, bad in zip(
            ITEMS, run(TARGET), run(selected), run(replayed), run(duplicate), run(broken)):
        print(f'{n:>3}        {tuple(old.values())}       {tuple(new.values())}'
              f'     {tuple(both.values())}         {decoy}                  {bad["fee"]}')
    wanted = signature(CHANGE, 'fee')
    assert run(duplicate)[:-1] == wanted[:-1] and run(duplicate)[-1] != wanted[-1]
    assert signature(broken, 'fee') != wanted
    assert signature(CHANGE, 'points') != signature(TARGET, 'points')
    local = TARGET.replace('1 + level(n)', '8 + level(n)')
    _, local_fee = project('fee', local)
    assert signature(local_fee, 'points') == signature(local, 'points')
    print('Local points edit preserved after fee extraction.')
    for field, target, rewrite, reason in [
        ('points', local_fee, REWRITE, 'destination changed points'),
        ('fee', TARGET, REWRITE + '\ndef copy(n): return 3 - level(n)',
         "fee matches ['summary[1]', 'copy']"),
        ('fee', TARGET.replace("'fee': 3", "'fee': 4"), REWRITE, 'destination changed fee'),
    ]:
        try:
            project(field, target, rewrite)
        except ValueError as error:
            assert str(error) == reason
            print('REFUSE', error)
        else:
            raise AssertionError(reason)
    print('PASS')


if __name__ == '__main__':
    if len(sys.argv) == 1:
        verify()
    elif sys.argv[1:] in (['fee'], ['points']):
        print(project(sys.argv[1])[1], end='')
    else:
        sys.exit('usage: proof.py [fee|points]')
