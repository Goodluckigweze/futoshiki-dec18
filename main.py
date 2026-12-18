import os
import sys


def solve_puzzle(n, givens, edges):
    cells = n * n
    full = (1 << (n + 1)) - 2  # bits 1..n
    # lt[v]: values below v; gt[v]: values above v.
    lt = [0] * (n + 2)
    gt = [0] * (n + 2)
    for v in range(1, n + 1):
        lt[v] = (1 << v) - 2
        gt[v] = full ^ ((1 << (v + 1)) - 2)
    peers = []
    units = []
    for r in range(n):
        units.append([r * n + c for c in range(n)])
    for c in range(n):
        units.append([r * n + c for r in range(n)])
    for i in range(cells):
        r, c = divmod(i, n)
        peers.append([r * n + k for k in range(n) if k != c] +
                     [k * n + c for k in range(n) if k != r])
    less_than = [[] for _ in range(cells)]   # cells that must exceed i
    greater_than = [[] for _ in range(cells)]  # cells that must be below i
    for a, b in edges:
        less_than[a].append(b)
        greater_than[b].append(a)

    # Chain-depth bounds: a cell with a chain of k cells below it is at
    # least k + 1, and symmetrically at most n - (chain above it).
    lo = [1] * cells
    hi = [n] * cells
    for _ in range(cells):
        changed = False
        for a, b in edges:
            if lo[b] < lo[a] + 1:
                lo[b] = lo[a] + 1
                changed = True
            if hi[a] > hi[b] - 1:
                hi[a] = hi[b] - 1
                changed = True
        if not changed:
            break

    start = []
    for i, g in enumerate(givens):
        if g:
            start.append(1 << g)
        else:
            start.append(full & ~((1 << lo[i]) - 2) & ((1 << (hi[i] + 1)) - 2))

    def propagate(dom, seed):
        """Narrow domains in place; return False on contradiction.

        Only cells reachable from the seed can narrow further, because a
        child domain differs from its already-propagated parent at the
        branched cell alone.
        """
        stack = list(seed)
        in_stack = [False] * cells
        for i in stack:
            in_stack[i] = True
        while True:
            while stack:
                i = stack.pop()
                in_stack[i] = False
                d = dom[i]
                if d == 0:
                    return False
                if d & (d - 1) == 0:  # singleton: clear peers
                    for p in peers[i]:
                        if dom[p] & d:
                            dom[p] &= ~d
                            if dom[p] == 0:
                                return False
                            if not in_stack[p]:
                                stack.append(p)
                                in_stack[p] = True
                low = (d & -d).bit_length() - 1
                high = d.bit_length() - 1
                keep_above = gt[low]
                for b in less_than[i]:
                    nd = dom[b] & keep_above
                    if nd != dom[b]:
                        if nd == 0:
                            return False
                        dom[b] = nd
                        if not in_stack[b]:
                            stack.append(b)
                            in_stack[b] = True
                keep_below = lt[high]
                for a in greater_than[i]:
                    nd = dom[a] & keep_below
                    if nd != dom[a]:
                        if nd == 0:
                            return False
                        dom[a] = nd
                        if not in_stack[a]:
                            stack.append(a)
                            in_stack[a] = True
            # Hidden singles: a value that fits in one cell of a unit.
            assigned = False
            for unit in units:
                once = 0
                twice = 0
                for i in unit:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                if once != full:
                    return False
                singles = once & ~twice
                if singles:
                    for i in unit:
                        d = dom[i]
                        hit = d & singles
                        if hit and d != hit:
                            dom[i] = hit
                            assigned = True
                            if not in_stack[i]:
                                stack.append(i)
                                in_stack[i] = True
            if not assigned:
                return True

    def search(dom, seed):
        if not propagate(dom, seed):
            return None
        # Branch on the most constrained open cell.
        best = -1
        best_count = n + 1
        for i, d in enumerate(dom):
            c = d.bit_count()
            if 1 < c < best_count:
                best = i
                best_count = c
                if c == 2:
                    break
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            child = dom[:]
            child[best] = bit
            solved = search(child, (best,))
            if solved is not None:
                return solved
        return None

    solved = search(start, range(cells))
    values = [d.bit_length() - 1 for d in solved]
    lines = []
    for r in range(n):
        lines.append(" ".join(map(str, values[r * n:(r + 1) * n])))
    return lines


def solve(data):
    it = iter(map(int, data.split()))
    out = []
    for _ in range(next(it, 0)):
        n = next(it)
        k = next(it)
        givens = [next(it) for _ in range(n * n)]
        edges = []
        for _ in range(k):
            r1 = next(it); c1 = next(it); r2 = next(it); c2 = next(it)
            edges.append((r1 * n + c1, r2 * n + c2))
        out.extend(solve_puzzle(n, givens, edges))
    return "\n".join(out) + ("\n" if out else "")


def main():
    try:
        name = os.listdir("/input")[0]
    except (FileNotFoundError, IndexError):
        sys.stdout.write(solve(sys.stdin.buffer.read()))
        return
    with open("/input/" + name, "rb") as f:
        result = solve(f.read())
    stem = name[:-3] if name.endswith(".in") else name
    with open("/output/" + stem + ".out", "w") as f:
        f.write(result)


main()
