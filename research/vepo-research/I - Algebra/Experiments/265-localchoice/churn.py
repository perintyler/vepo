from collections import Counter, defaultdict


def choose(edges):
    outgoing = defaultdict(list)
    for source, target, files in edges:
        outgoing[source].append((target, files))

    best = None
    charged_edge_visits = 0

    def visit(path, touches, total):
        nonlocal best, charged_edge_visits
        if path[-1] == 281:
            candidate = (max(touches.values(), default=0), total, path)
            if best is None or candidate < best:
                best = candidate
            return

        for target, files in outgoing[path[-1]]:
            charged_edge_visits += 1
            if target not in path:
                next_touches = touches.copy()
                next_touches.update(files)
                visit(path + (target,), next_touches, total + len(files))

    visit((239,), Counter(), 0)
    if best is None:
        raise ValueError("No path from 239 to 281")
    return best[2], charged_edge_visits
