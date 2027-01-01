import ast


def _target_names(target):
    if isinstance(target, ast.Name):
        return (target.id,)
    if isinstance(target, (ast.Tuple, ast.List)):
        return tuple(name for item in target.elts for name in _target_names(item))
    if isinstance(target, ast.Starred):
        return _target_names(target.value)
    return ()


def _defined_names(statement):
    if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return (statement.name,)
    if isinstance(statement, (ast.Import, ast.ImportFrom)):
        names = []
        for alias in statement.names:
            if alias.name == '*':
                continue
            names.append(alias.asname or (alias.name.split('.')[0] if isinstance(statement, ast.Import) else alias.name))
        return tuple(names)
    if isinstance(statement, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
        targets = statement.targets if isinstance(statement, ast.Assign) else (statement.target,)
        return tuple(name for target in targets for name in _target_names(target))
    return ()


def _loaded_names(statement):
    names = {node.id for node in ast.walk(statement)
             if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)}
    for node in ast.walk(statement):
        if isinstance(node, ast.AugAssign):
            names.update(_target_names(node.target))
    return names


def focus(source, roots):
    tree = ast.parse(source)
    statements = tree.body
    definitions = {}
    for index, statement in enumerate(statements):
        for name in _defined_names(statement):
            definitions.setdefault(name, []).append(index)

    selected = set()
    pending = []
    for root in roots:
        matches = definitions.get(root)
        if not matches:
            raise ValueError(root)
        for index in matches:
            if index not in selected:
                selected.add(index)
                pending.append(index)

    cursor = 0
    while cursor < len(pending):
        index = pending[cursor]
        cursor += 1
        for name in _loaded_names(statements[index]):
            for dependency in definitions.get(name, ()):
                if dependency not in selected:
                    selected.add(dependency)
                    pending.append(dependency)

    spans = []
    for index, statement in enumerate(statements):
        if index not in selected:
            continue
        first = statement.lineno
        for decorator in getattr(statement, 'decorator_list', ()):
            first = min(first, decorator.lineno)
        spans.append((first, statement.end_lineno))
    return tuple(spans)
