"""Fixed-width pending-task feedback, with no shared table. See CELLS.md."""
from math import comb


class Cells:
    """Public parameters. Task indices and cell indices start at zero."""

    def __init__(self, tasks, pending_cap, decoded_cap):
        if (any(type(x) is not int for x in (tasks, pending_cap, decoded_cap))
                or not 1 <= pending_cap <= decoded_cap <= tasks):
            raise ValueError("expected integer caps 1 <= pending <= decoded <= tasks")
        self.tasks = tasks
        self.k = pending_cap
        size, extra = divmod(decoded_cap, self.k)
        self.cells = (tasks - extra + size - 1) // size
        # Balance the cells, placing the longer cells first.
        self.short, self.long_count = divmod(tasks, self.cells)
        self.count = comb(self.cells, self.k)
        self.width = (self.count - 1).bit_length()

    def _cell(self, task):
        boundary = (self.short + 1) * self.long_count
        if task < boundary:
            return task // (self.short + 1)
        return self.long_count + (task - boundary) // self.short

    def _start(self, cell):
        return self.short * cell + min(cell, self.long_count)

    def encode(self, pending):
        seen = set()
        for task in pending:
            if type(task) is not int or not 0 <= task < self.tasks:
                raise ValueError("invalid task index")
            seen.add(task)
            if len(seen) > self.k:
                raise ValueError("pending cap exceeded")
        marked = {self._cell(task) for task in seen}
        for cell in range(self.k):
            if len(marked) == self.k:
                break
            marked.add(cell)
        rank = sum(comb(cell, j) for j, cell in enumerate(sorted(marked), 1))
        return format(rank, f"0{self.width}b") if self.width else ""

    def decode(self, bits):
        if (not isinstance(bits, str) or len(bits) != self.width
                or not set(bits) <= {"0", "1"}):
            raise ValueError("expected a fixed-width binary string")
        rank = int(bits or "0", 2)
        if rank >= self.count:
            raise ValueError("unused code point")
        tasks = set()
        upper = self.cells
        for j in range(self.k, 0, -1):
            # Largest cell x below upper with C(x,j) <= rank.
            low, high = j - 1, upper
            while low + 1 < high:
                mid = (low + high) // 2
                if comb(mid, j) <= rank:
                    low = mid
                else:
                    high = mid
            rank -= comb(low, j)
            tasks.update(range(self._start(low), self._start(low + 1)))
            upper = low
        return tasks
