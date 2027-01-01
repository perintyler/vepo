
def windows(source, spans, overhead):
    lines = source.splitlines(keepends=True)
    n = len(lines)
    req = sorted((a, b) for a, b in spans)
    if not req: return ()
    merged = []
    for a, b in req:
        if merged and a <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else: merged.append((a, b))
    out = [merged[0]]
    for a, b in merged[1:]:
        p, q = out[-1]
        gapbytes = sum(len(x.encode('utf-8')) for x in lines[q:a-1])
        if gapbytes <= overhead: out[-1] = (p, b)
        else: out.append((a, b))
    return tuple(out)


def render(source, windows):
    lines = source.splitlines(keepends=True)
    starts = [0]
    for line in lines: starts.append(starts[-1] + len(line))
    return tuple((starts[a-1], starts[b], ''.join(lines[a-1:b])) for a, b in windows)

