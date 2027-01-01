"""Least arity of an arbitrary future distinction. Model as in COLOR.md."""
from itertools import permutations
from math import inf
import re
from subprocess import Popen, PIPE
from ancestor_color import Kind, combine, score, smtsum


def shortest(a, b, interface):
    if not interface:
        return None
    mat = [a.distances(i) + b.distances(i) for i in interface]
    depth = max(d for row in mat for d in row if d != inf)
    kinds = [Kind(i) for i in range(len(mat))]
    for i, j in permutations(range(len(mat)), 2):
        for d in range(depth+1):
            if d or i < j or depth == 0:
                kinds.append(Kind(i, j, d, d == depth))
    table = [combine(k, mat) for k in kinds]
    spec = ['(set-logic QF_LIA)']
    variables = []
    xs, zs = [], []
    for i, typ in enumerate(kinds):
        x, z = f'x{i}', f'z{i}'
        xs.append(x)
        zs.append(z if typ.tail else '0')
        for var in ([x,z] if typ.tail else [x]):
            variables.append(var)
            spec += [f'(declare-const {var} Int)', f'(assert (>= {var} 0))']
        if typ.tail:
            spec.append(f'(assert (=> (= {x} 0) (= {z} 0)))')
    spec.append(f'(assert (>= {smtsum(xs)} 2))')

    # Arithmetic tree for each lexicographic minimum. Lower IDs win exact ties.
    offset = 0
    for prefix, world in [('a',a), ('b',b)]:
        seen, cost, color = 'false', '0', '0'
        for j, name in enumerate(sorted(world.parents), offset):
            unreachable = [x for x,(base,_) in zip(xs,table) if base[j]==inf]
            spec.append(f'(define-fun ok{j} () Bool (= {smtsum(unreachable)} 0))')
            finite = [f'(* {base[j]} {x})' for x,(base,_) in zip(xs,table)
                      if base[j] not in (0,inf)]
            finite += [z for z,(_,s) in zip(zs,table) if s[j]]
            spec.append(f'(define-fun d{j} () Int {smtsum(finite)})')
            spec.append(f'(define-fun win{j} () Bool (and ok{j} (or (not {seen}) (< d{j} {cost}))))')
            spec.append(f'(define-fun s{j} () Int (ite win{j} d{j} {cost}))')
            spec.append(f'(define-fun c{j} () Int (ite win{j} {world.colors[name]} {color}))')
            spec.append(f'(define-fun f{j} () Bool (or ok{j} {seen}))')
            seen, cost, color = f'f{j}', f's{j}', f'c{j}'
        spec += [f'(define-fun {prefix}f () Bool {seen})',
                 f'(define-fun {prefix}sum () Int {cost})',
                 f'(define-fun {prefix}c () Int {color})']
        offset += len(world.parents)
    spec += ['(assert (or (distinct af bf) (distinct asum bsum) (distinct ac bc)))',
             f'(minimize {smtsum(xs)})', '(check-sat)']
    with Popen(['z3','-in','-smt2'], stdin=PIPE, stdout=PIPE, text=True) as proc:
        print('\n'.join(spec), file=proc.stdin, flush=True)
        status = proc.stdout.readline().strip()
        if status == 'unsat':
            proc.communicate('(exit)\n')
            return None
        if status != 'sat':
            proc.kill()
            raise RuntimeError(status)
        text,_ = proc.communicate('(get-value ('+' '.join(variables)+'))\n(exit)\n')
        assert proc.returncode == 0
    values = {v:int(x) for v,x in re.findall(r'\(([xz]\d+)\s+(\d+)\)', text)}
    assert set(values)==set(variables),text
    rows = [(t,values[x],values.get(z,0)) for t,x,z in zip(kinds,xs,zs) if values[x]]
    assert sum(x for _,x,_ in rows)>=2
    low, high = sorted(score(w, interface, rows) for w in (a,b))
    assert low != high
    return rows, None if low[1]!=high[1] else (low[0],1-low[1])
