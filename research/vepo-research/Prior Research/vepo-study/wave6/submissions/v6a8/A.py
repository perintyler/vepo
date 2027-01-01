import ast


def focus(source, roots):
    tree = ast.parse(source)
    stmts = list(tree.body)
    defs = {}
    loaded = []
    for i, s in enumerate(stmts):
        names = set()
        if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(s.name)
        elif isinstance(s, ast.Import):
            names.update(a.asname or a.name.split('.')[0] for a in s.names)
        elif isinstance(s, ast.ImportFrom):
            names.update(a.asname or a.name for a in s.names if a.name != '*')
        elif isinstance(s, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            targets = s.targets if isinstance(s, ast.Assign) else [s.target]
            stack = list(targets)
            while stack:
                t = stack.pop()
                if isinstance(t, ast.Name): names.add(t.id)
                elif isinstance(t, (ast.Tuple, ast.List)): stack.extend(t.elts)
                elif isinstance(t, ast.Starred): stack.append(t.value)
        defs.append if False else None
        for n in names: defs.setdefault(n, []).append(i)
        loads = {n.id for n in ast.walk(s) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
        if isinstance(s, ast.AugAssign) and isinstance(s.target, ast.Name): loads.add(s.target.id)
        loaded.append(loads)
    missing = set(roots) - defs.keys()
    if missing: raise ValueError('undefined root')
    chosen = set()
    todo = [i for r in roots for i in defs[r]]
    while todo:
        i = todo.pop()
        if i in chosen: continue
        chosen.add(i)
        for n in loaded[i]: todo.extend(defs.get(n, ()))
    lines = source.splitlines()
    out = []
    for i in sorted(chosen):
        s = stmts[i]
        line = min([s.lineno] + [d.lineno for d in getattr(s, 'decorator_list', [])])
        out.append((line, s.end_lineno))
    return tuple(out)

