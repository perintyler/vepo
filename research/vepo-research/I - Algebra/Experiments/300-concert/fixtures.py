def fixtures():
    def dag(path, snapshots, edges):
        return {
            (i, j): [(path, snapshots[i], snapshots[j])]
            for i, j in edges
        }

    regular = (0o100644, b"A")
    executable = (0o100755, b"A")
    symlink = (0o120000, b"B")
    gitlink = (0o160000, b"C")
    diamond = [(-1, 0), (-1, 1), (0, 2), (1, 2)]

    return [
        dag(b"_independent1/plain", {-1: None, 0: regular}, [(-1, 0)]),
        dag(b"_independent2/\n\t", {-1: None, 0: symlink, 1: None},
            [(-1, 0), (0, 1)]),
        dag(b"_independent3/\xff", {-1: None, 0: regular, 1: executable, 2: symlink},
            diamond),
        dag(b"_independent4/-leading", {-1: None, 0: gitlink, 1: symlink, 2: None},
            diamond),
        dag(b"_independent5/ space ", {-1: None, 0: regular, 1: gitlink, 2: executable},
            diamond),
        dag(b"_independent6/a\\b", {-1: None, 0: regular, 1: executable, 2: gitlink},
            [(-1, 0), (0, 1), (1, 2)]),
    ]
