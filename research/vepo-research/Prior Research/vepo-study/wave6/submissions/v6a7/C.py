def plan(sources, requests):
    """Return simultaneous, validated text edits for canonical repo paths."""
    resolved = []
    for path, old, new in requests:
        if not old:
            raise ValueError("old text must be nonempty")
        if path in sources:
            canonical = path
        elif "/" not in path:
            matches = [candidate for candidate in sources if candidate.rsplit("/", 1)[-1] == path]
            if len(matches) != 1:
                raise ValueError("unknown or ambiguous path")
            canonical = matches[0]
        else:
            raise ValueError("unknown path")

        if old == new:
            raise ValueError("no-op edit")
        text = sources[canonical]
        first = text.find(old)
        if first < 0:
            raise ValueError("old text not found")
        if text.find(old, first + 1) >= 0:
            raise ValueError("old text occurs more than once")
        resolved.append((canonical, first, first + len(old), new))

    by_path = {}
    for canonical, start, end, replacement in resolved:
        by_path.setdefault(canonical, []).append((start, end, replacement))

    result = []
    for canonical in sorted(by_path):
        edits = sorted(by_path[canonical], key=lambda edit: (edit[0], edit[1]))
        previous_end = -1
        for start, end, _ in edits:
            if start < previous_end:
                raise ValueError("overlapping edits")
            previous_end = end

        original = sources[canonical]
        pieces = []
        cursor = 0
        for start, end, replacement in edits:
            pieces.extend((original[cursor:start], replacement))
            cursor = end
        pieces.append(original[cursor:])
        updated = "".join(pieces)
        if updated == original:
            raise ValueError("file unchanged")
        result.append((canonical, updated))
    return tuple(result)
