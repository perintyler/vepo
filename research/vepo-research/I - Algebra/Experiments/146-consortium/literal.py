def literal(snapshot, job):
    result = dict(snapshot)
    for path, old, new in job:
        if old is None:
            if any(
                leaf == path
                or leaf.startswith(path + b"/")
                or path.startswith(leaf + b"/")
                for leaf in result
            ):
                return None
        else:
            current = result.get(path)
            if current is None or type(current) is not type(old) or current != old:
                return None

        if new is None:
            result.pop(path, None)
        else:
            result[path] = new

    return result


assert literal({b"a/b": 1}, [(b"z", None, 2), (b"a", None, 3)]) is None
assert literal({b"a": 1}, [(b"a", True, None)]) is None
