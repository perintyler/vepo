import ast


def _defined_names(statement):
    if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        yield statement.name
        return

    if isinstance(statement, ast.Import):
        for alias in statement.names:
            yield alias.asname or alias.name.split(".", 1)[0]
        return

    if isinstance(statement, ast.ImportFrom):
        for alias in statement.names:
            yield alias.asname or alias.name
        return

    if isinstance(statement, ast.Assign):
        targets = list(statement.targets)
    elif isinstance(statement, (ast.AnnAssign, ast.AugAssign)):
        targets = [statement.target]
    else:
        return

    while targets:
        target = targets.pop()
        if isinstance(target, ast.Name):
            yield target.id
        elif isinstance(target, (ast.Tuple, ast.List)):
            targets.extend(target.elts)
        elif isinstance(target, ast.Starred):
            targets.append(target.value)


def _loaded_names(statement):
    for node in ast.walk(statement):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            yield node.id
    if isinstance(statement, ast.AugAssign) and isinstance(statement.target, ast.Name):
        yield statement.target.id


def focus(source, roots):
    """Return source-ordered spans for definitions reachable from roots."""
    statements = ast.parse(source).body
    definitions = {}
    for index, statement in enumerate(statements):
        for name in set(_defined_names(statement)):
            definitions.setdefault(name, []).append(index)

    selected = set()
    worklist = []
    seen_names = set()

    for root in roots:
        if root not in definitions:
            raise ValueError(f"undefined root: {root}")
        worklist.append(root)

    while worklist:
        name = worklist.pop()
        if name in seen_names:
            continue
        seen_names.add(name)
        for index in definitions.get(name, ()):
            if index not in selected:
                selected.add(index)
                worklist.extend(_loaded_names(statements[index]))

    spans = []
    for index in sorted(selected):
        statement = statements[index]
        first_line = min(
            [statement.lineno]
            + [decorator.lineno for decorator in getattr(statement, "decorator_list", ())]
        )
        spans.append((first_line, statement.end_lineno))
    return tuple(spans)
