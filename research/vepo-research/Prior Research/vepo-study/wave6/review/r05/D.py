
def locate(text, anchors):
    anchors = tuple(anchors)
    if not anchors: return ()
    if any(not a for a in anchors): raise ValueError('empty anchor')
    first, cursor = [], 0
    for a in anchors:
        p = text.find(a, cursor)
        if p < 0: raise ValueError('impossible placement')
        first.append(p); cursor = p + len(a)
    last, cursor = [0] * len(anchors), len(text)
    for i in range(len(anchors)-1, -1, -1):
        a = anchors[i]
        p = text.rfind(a, 0, cursor)
        if p < 0: raise ValueError('impossible placement')
        last[i] = p; cursor = p
    if first != last: raise ValueError('ambiguous placement')
    return tuple(first)


def translate(old, current, spans):
    anchors = []
    for a, b in spans:
        if isinstance(a, bool) or isinstance(b, bool) or not isinstance(a, int) or not isinstance(b, int) or a < 0 or b <= a or b > len(old):
            raise ValueError('invalid range')
        if anchors and a < anchors[-1][1]: raise ValueError('invalid ranges')
        anchors.append((a, b))
    positions = locate(current, [old[a:b] for a,b in anchors])
    return tuple((p, p + b-a) for p, (a,b) in zip(positions, anchors))

