
def plan(sources, requests):
    edits = {}
    for path, old, new in requests:
        if not old: raise ValueError('empty old')
        if path in sources: key = path
        elif '/' not in path:
            found = [p for p in sources if p.rsplit('/', 1)[-1] == path]
            if len(found) != 1: raise ValueError('unknown or ambiguous path')
            key = found[0]
        else: raise ValueError('unknown path')
        text = sources[key]
        positions = []
        pos = text.find(old)
        while pos >= 0:
            positions.append(pos); pos = text.find(old, pos + 1)
        if len(positions) != 1 or old == new: raise ValueError('invalid substitution')
        edits.setdefault(key, []).append((positions[0], positions[0] + len(old), new))
    result = []
    for path, es in sorted(edits.items()):
        es.sort()
        chunks, cursor = [], 0
        for a, b, replacement in es:
            if a < cursor: raise ValueError('overlapping edits')
            chunks.extend((sources[path][cursor:a], replacement)); cursor = b
        chunks.append(sources[path][cursor:])
        final = ''.join(chunks)
        if final == sources[path]: raise ValueError('no-op')
        result.append((path, final))
    return tuple(result)

