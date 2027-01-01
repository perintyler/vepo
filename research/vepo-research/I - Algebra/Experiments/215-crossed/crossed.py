"""An exact separation between local history and completed-set labels."""

# Team A has x,a,y,e. Team B has b,c,d. H has h,w.
ORDERS = ("xhdbaycwe", "xheycbawd")


class Crossed:
    def __init__(self, m, r):
        if min(m, r) <= 0:
            raise ValueError("positive sizes required")
        self.m, self.r = m, r
        self.down = []
        self.teams = []
        self.groups = {}
        self.names = []
        for name in ORDERS[0]+"t":
            size = 1 if name in "hw" else r if name == "t" else m
            self.groups[name] = []
            for i in range(size):
                v = len(self.teams)
                self.names.append((name, i))
                self.groups[name].append(v)
                team = (2*i if name in "xaye" else 2*i+1 if name in "bcd"
                        else 2*m if name in "hw" else 2*m+1+i)
                self.teams.append(team)
                d = 1 << v
                for p in {"a":"b", "b":"x", "c":"y", "d":"h", "e":"h",
                          "h":"x", "w":"y", "t":"xw"}.get(name, ""):
                    indices = self.groups[p]
                    for j in indices if name in "hwt" or p in "hw" else [indices[i]]:
                        d |= self.down[j]
                self.down.append(d)

    def order(self, k):
        return tuple(v for g in ORDERS[k]+"t" for v in self.groups[g])


def vote(history, remember_a, remember_b, sender):
    """One source's x certificate. Only the local projection is read."""
    present = set(history)
    if sender == "A":
        if "x" not in present:
            return False
        if not remember_a and not remember_b:
            return True
        if "y" not in present:
            return False
        if remember_a:
            end = max(history.index("x"), history.index("y"))+1
            present = set(history[:end])
        return "e" not in present and (not remember_b or "a" not in present)
    if sender != "B":
        raise ValueError("unknown sender")
    if not remember_b or "b" not in present:
        return False
    earlier = history[:history.index("b")]
    return "d" not in earlier and (not remember_a or "c" not in earlier)


def replay(graph, seq, memory):
    """Charge the ordinary direct edges and actual changes to target labels."""
    m, r = graph.m, graph.r
    if len(memory) != m:
        raise ValueError("missing policies")
    histories = [[] for _ in range(2*m+1)]
    done = cost = 0
    for v in seq:
        if done >> v & 1 or graph.down[v] & ~(done | (1 << v)):
            raise ValueError("illegal step")
        done |= 1 << v
        g, i = graph.names[v]
        if g == "t":
            continue
        h = histories[graph.teams[v]]
        if g in "hw":
            cost += (2*m if g == "h" else 0)
            cost += r if g == "w" or "w" in h else 0
        else:
            cost += {"x": 2, "y": 2, "b": 1}.get(g, 0)
            sender = "A" if g in "xaye" else "B"
            before = vote(h, *memory[i], sender)
            after = vote(h+[g], *memory[i], sender)
            cost += r*(before != after)
        h.append(g)
    return cost
