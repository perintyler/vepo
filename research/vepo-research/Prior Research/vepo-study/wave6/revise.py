from pathlib import Path
p=Path('final/context_edit.py')
s=p.read_text().replace('import json','import io\nimport json\nimport tokenize')
s=s.replace('''    required = list(focus(source, roots))
    tree = ast.parse(source)''','''    raw = source.encode("utf-8")
    encoding, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
    if encoding not in ("utf-8", "utf-8-sig"):
        raise ValueError("only UTF-8 Python sources are supported")
    parsed = source.removeprefix("\\ufeff")
    required = list(focus(parsed, roots))
    tree = ast.parse(parsed)
    # A parenthesized decorator expression can start several lines after @.
    normalized = parsed.replace("\\r\\n", "\\n").replace("\\r", "\\n")
    marks = [t.start[0] for t in tokenize.generate_tokens(io.StringIO(normalized).readline)
             if t.string == "@" and t.start[1] == 0]
    selected = {last for _, last in required}''')
s=s.replace('''        if isinstance(node, (ast.Import, ast.ImportFrom)) or (''','''        if getattr(node, "decorator_list", ()) and node.end_lineno in selected:
            first = node.decorator_list[0].lineno
            required.append((max(m for m in marks if m <= first), node.end_lineno))
        if isinstance(node, (ast.Import, ast.ImportFrom)) or (''')
i=s.index('    # splitlines')
j=s.index('    if overhead is None:',i)
s=s[:i]+'''    # Map Python physical line numbers to splitlines indices. Extra Unicode
    # separators in a comment or literal must not expose unrelated statements.
    bounds = [0]
    for line in normalized.split("\\n"):
        bounds.append(bounds[-1] + len((line + "\\n").splitlines(keepends=True)))
    required = [(bounds[a-1] + 1, bounds[b]) for a, b in required]
'''+s[j:]
s=s.replace('def _snapshot(pin, targets, overhead):','''def _guards(pin, targets):
    report = json.loads(vepo("syntax", "--json", "--delta", pin, *targets))
    row, = report["results"]
    if (row["delta_id"] != pin or row["status"] != "clean" or row.get("draft") is not None
            or [f["path"] for f in row["files"]] != list(targets)):
        raise ValueError("expected a clean, pinned source report")
    guards = {}
    for f in row["files"]:
        if f["issue"] is not None or not re.fullmatch("[0-9a-f]{64}", f["digest"]):
            raise ValueError("invalid syntax receipt")
        guards[f["path"]] = f["digest"]
    return guards


def _snapshot(pin, targets, overhead):''')
s=s.replace('    return {"pin": pin, "targets": targets, "overhead": overhead, "windows": result}, sources','''    return {"pin": pin, "targets": targets, "overhead": overhead,
            "guards": _guards(pin, targets), "windows": result}, sources''')
s=s.replace('if json.loads(json.dumps(fresh)) != json.loads(json.dumps(bundle)):', 'if json.dumps(fresh, sort_keys=True) != json.dumps(bundle, sort_keys=True):')
s=s.replace('        compile(content, path, "exec", dont_inherit=True)','''        raw = content.encode("utf-8")
        encoding, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
        if encoding not in ("utf-8", "utf-8-sig"):
            raise ValueError("replacement must preserve UTF-8 decoding")
        compile(raw, path, "exec", dont_inherit=True)''')
s=s.replace('{"path": path, "content": content}', '{"path": path, "content": content, "expected_digest": fresh["guards"][path]}')
s=s.replace('    result = {}\n    for p, rows', '    _guards(current, fresh["targets"])\n    result = {}\n    for p, rows')
p.write_text(s)
