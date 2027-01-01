import ast
from collections import defaultdict


def _target_names(target):
    pending = [target]
    while pending:
        node = pending.pop()
        if isinstance(node, ast.Name):
            yield node.id
        elif isinstance(node, (ast.List, ast.Tuple)):
            pending.extend(node.elts)
        elif isinstance(node, ast.Starred):
            pending.append(node.value)


def _definitions(statement):
    if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        yield statement.name
    elif isinstance(statement, ast.Import):
        for alias in statement.names:
            yield alias.asname or alias.name.split(".", 1)[0]
    elif isinstance(statement, ast.ImportFrom):
        for alias in statement.names:
            yield alias.asname or alias.name
    elif isinstance(statement, ast.Assign):
        for target in statement.targets:
            yield from _target_names(target)
    elif isinstance(statement, (ast.AnnAssign, ast.AugAssign)):
        yield from _target_names(statement.target)


def focus(source, roots):
    statements = ast.parse(source).body
    by_name = defaultdict(list)
    for index, statement in enumerate(statements):
        for name in _definitions(statement):
            by_name[name].append(index)

    pending = list(roots)
    for name in pending:
        if name not in by_name:
            raise ValueError(f"Undefined root: {name!r}")

    seen_names = set()
    selected = set()
    while pending:
        name = pending.pop()
        if name in seen_names:
            continue
        seen_names.add(name)
        for index in by_name.get(name, ()):
            if index in selected:
                continue
            selected.add(index)
            for node in ast.walk(statements[index]):
                if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                    pending.append(node.id)
                elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name):
                    pending.append(node.target.id)

    spans = []
    for index in sorted(selected):
        statement = statements[index]
        first_line = statement.lineno
        for decorator in getattr(statement, "decorator_list", ()):
            first_line = min(first_line, decorator.lineno)
        spans.append((first_line, statement.end_lineno))
    return tuple(spans)
