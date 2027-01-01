from collections import defaultdict


def plan(sources, requests):
    if not requests:
        return ()

    by_basename = defaultdict(list)
    for path in sources:
        by_basename[path.rsplit("/", 1)[-1]].append(path)

    edits = defaultdict(list)
    for path, old, new in requests:
        if path not in sources:
            matches = by_basename.get(path, ()) if "/" not in path else ()
            if len(matches) != 1:
                raise ValueError(f"Unknown or ambiguous path: {path!r}")
            path = matches[0]

        if not old or old == new:
            raise ValueError(f"Empty search or no-op edit: {path!r}")
        original = sources[path]
        start = original.find(old)
        if start < 0 or original.find(old, start + 1) >= 0:
            raise ValueError(f"Search must occur exactly once: {path!r}")
        edits[path].append((start, start + len(old), new))

    result = []
    for path in sorted(edits):
        original = sources[path]
        cursor = 0
        parts = []
        for start, end, new in sorted(edits[path]):
            if start < cursor:
                raise ValueError(f"Overlapping edits: {path!r}")
            parts.extend((original[cursor:start], new))
            cursor = end
        parts.append(original[cursor:])
        updated = "".join(parts)
        if updated == original:
            raise ValueError(f"No net change: {path!r}")
        result.append((path, updated))
    return tuple(result)
