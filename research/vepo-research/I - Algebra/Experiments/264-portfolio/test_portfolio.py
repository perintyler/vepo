import unittest

from portfolio import check, optimize, edge_set


def fork():
    return {"jobs":[[[-1,1,[x]]] for x in ("x","x","y")]+[
        [[i,0,[]] for i in range(3)], [[3,1,["y"]]], [[3,1,["x"]]],
        [[4,0,[]],[5,0,[]]]], "target":["x","y"]}


def group(*paths):
    return [list(e) for e in sorted(set().union(*(edge_set(p,6) for p in paths)))]


class Portfolio(unittest.TestCase):
    def test_overlap_attack(self):
        s = fork()
        p = optimize(s)
        self.assertEqual(check(s,p), {"lower":2,"upper":2,"optimal":True,"routes":3})
        pu,qu,rv = [0,3,4,6],[1,3,4,6],[2,3,5,6]
        p["modes"] = [group(pu,qu),group(qu)]
        p["packing"] = [pu,rv]
        with self.assertRaisesRegex(ValueError, "missing route"):
            check(s,p)
        p["modes"] = [group(pu,qu,rv)]
        with self.assertRaisesRegex(ValueError, "unsafe"):
            check(s,p)

    def test_costs(self):
        s = fork()
        for bad in ([[2,1,4]], [[2,2,3]], [], [[1,0,3]]):
            p = optimize(s)
            p["frontier"] = bad
            with self.assertRaises(ValueError):
                check(s,p)

    def test_witness(self):
        p = optimize(fork())
        p["packing"][1] = p["packing"][0]
        with self.assertRaisesRegex(ValueError, "compatible"):
            check(fork(),p)

    def test_empty(self):
        s = {"jobs":[], "target":[]}
        self.assertEqual(check(s,optimize(s))["routes"],1)
        s["target"].append("unavailable")
        with self.assertRaises(ValueError):
            optimize(s)

    def test_duplicate(self):
        s = fork()
        s["jobs"][0] *= 2
        with self.assertRaises(ValueError):
            optimize(s)

    def test_select(self):
        from portfolio import select
        spec = fork()
        result = optimize(spec)
        paths = set()
        for k in range(2):
            n = select(spec,result,k,0)["mode_size"]
            for r in range(n):
                paths.add(tuple(select(spec,result,k,r)["route"]))
            with self.assertRaises(ValueError):
                select(spec,result,k,n)
        self.assertEqual(len(paths),3)
