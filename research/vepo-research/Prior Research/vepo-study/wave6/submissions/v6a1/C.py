"""Plan simultaneous literal substitutions in original source files."""


def plan(sources, requests):
    """Return changed path and text pairs sorted by canonical path."""
    if not requests:
        return ()

    paths_by_basename = {}
    for canonical_path in sources:
        basename = canonical_path.rsplit("/", 1)[-1]
        if basename in paths_by_basename:
            paths_by_basename[basename] = None
        else:
            paths_by_basename[basename] = canonical_path

    edits_by_path = {}
    for path, old, new in requests:
        if path in sources:
            canonical_path = path
        else:
            canonical_path = paths_by_basename.get(path)
            if canonical_path is None:
                raise ValueError(f"Unknown or ambiguous path: {path!r}")

        if not old or old == new:
            raise ValueError("An edit must replace nonempty text with different text")
        original = sources[canonical_path]
        start = original.find(old)
        if start == -1 or original.find(old, start + 1) != -1:
            raise ValueError(f"Edit text must occur exactly once in {canonical_path!r}")
        edits_by_path.setdefault(canonical_path, []).append(
            (start, start + len(old), new)
        )

    results = []
    for canonical_path in sorted(edits_by_path):
        original = sources[canonical_path]
        parts = []
        cursor = 0
        for start, end, new in sorted(edits_by_path[canonical_path]):
            if start < cursor:
                raise ValueError(f"Overlapping edits in {canonical_path!r}")
            parts.extend((original[cursor:start], new))
            cursor = end
        parts.append(original[cursor:])
        updated = "".join(parts)
        if updated == original:
            raise ValueError(f"Edits leave {canonical_path!r} unchanged")
        results.append((canonical_path, updated))
    return tuple(results)
