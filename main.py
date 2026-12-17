import os
import sys
from os import listdir, path

POP = [bin(i).count("1") for i in range(256)]


def solve_one(n, grid, ineq):
    m = n * n
    full = (1 << n) - 1
    # peers[i]: bitmask-free list of row/col mates
    peers = []
    for i in range(m):
        r, c = divmod(i, n)
        ps = [r * n + j for j in range(n) if j != c]
        ps += [j * n + c for j in range(n) if j != r]
        peers.append(ps)
    greater = [[] for _ in range(m)]  # cells that must exceed i
    lesser = [[] for _ in range(m)]   # cells that must be below i
    for a, b in ineq:
        greater[a].append(b)
        lesser[b].append(a)
    # chain bounds: longest inequality chain below/above each cell
    lo = [1] * m
    hi = [n] * m
    order = list(range(m))
    for _ in range(m):
        changed = False
        for a, b in ineq:
            if lo[b] < lo[a] + 1:
                lo[b] = lo[a] + 1
                changed = True
            if hi[a] > hi[b] - 1:
                hi[a] = hi[b] - 1
                changed = True
        if not changed:
            break
    dom0 = []
    for i in range(m):
        g = grid[i]
        if g:
            dom0.append(1 << (g - 1))
        else:
            dom0.append(full & ~((1 << (lo[i] - 1)) - 1) & ((1 << hi[i]) - 1))
    units = []
    for r in range(n):
        units.append([r * n + c for c in range(n)])
    for c in range(n):
        units.append([r * n + c for r in range(n)])
    cell_units = [[] for _ in range(m)]
    for ui, u in enumerate(units):
        for i in u:
            cell_units[i].append(ui)
    def propagate(dom, seed):
        stack = list(seed)
        inq = bytearray(m)
        for i in stack:
            inq[i] = 1
        dirty = bytearray(len(units))
        for i in seed:
            for ui in cell_units[i]:
                dirty[ui] = 1
        while stack:
            i = stack.pop()
            inq[i] = 0
            d = dom[i]
            if d == 0:
                return False
            if d & (d - 1) == 0:
                for p in peers[i]:
                    dp = dom[p]
                    if dp & d:
                        dp &= ~d
                        if dp == 0:
                            return False
                        dom[p] = dp
                        if not inq[p]:
                            inq[p] = 1
                            stack.append(p)
                        for ui in cell_units[p]:
                            dirty[ui] = 1
            mn = (d & -d).bit_length()
            if mn < n:
                keep = full ^ ((1 << mn) - 1)
                for g in greater[i]:
                    dg = dom[g]
                    nd = dg & keep
                    if nd != dg:
                        if nd == 0:
                            return False
                        dom[g] = nd
                        if not inq[g]:
                            inq[g] = 1
                            stack.append(g)
                        for ui in cell_units[g]:
                            dirty[ui] = 1
            mx = d.bit_length()
            if mx > 1:
                keep = (1 << (mx - 1)) - 1
                for l in lesser[i]:
                    dl = dom[l]
                    nd = dl & keep
                    if nd != dl:
                        if nd == 0:
                            return False
                        dom[l] = nd
                        if not inq[l]:
                            inq[l] = 1
                            stack.append(l)
                        for ui in cell_units[l]:
                            dirty[ui] = 1
            if not stack:
                # hidden singles in dirty units
                for ui in range(len(units)):
                    if not dirty[ui]:
                        continue
                    dirty[ui] = 0
                    once = 0
                    twice = 0
                    for i2 in units[ui]:
                        d2 = dom[i2]
                        twice |= once & d2
                        once |= d2
                    if once != full:
                        return False
                    # naked pairs: two cells with the same 2-mask
                    # clear those values from the rest of the unit
                    seen2 = {}
                    for i2 in units[ui]:
                        d2 = dom[i2]
                        if POP[d2] == 2:
                            if d2 in seen2:
                                for i3 in units[ui]:
                                    if i3 != i2 and i3 != seen2[d2] and dom[i3] & d2:
                                        nd = dom[i3] & ~d2
                                        if nd == 0:
                                            return False
                                        dom[i3] = nd
                                        if not inq[i3]:
                                            inq[i3] = 1
                                            stack.append(i3)
                                        for uj in cell_units[i3]:
                                            dirty[uj] = 1
                            else:
                                seen2[d2] = i2
                    hidden = once & ~twice
                    if hidden:
                        for i2 in units[ui]:
                            d2 = dom[i2]
                            h = d2 & hidden
                            if h and d2 != h:
                                dom[i2] = h
                                if not inq[i2]:
                                    inq[i2] = 1
                                    stack.append(i2)
                                for uj in cell_units[i2]:
                                    dirty[uj] = 1
        return True
    def search(dom):
        # pick undecided cell with fewest values; ties go to the
        # cell with the most inequality neighbours
        best = -1
        best_key = None
        for i in range(m):
            d = dom[i]
            if d & (d - 1):
                key = (POP[d], -len(greater[i]) - len(lesser[i]))
                if best_key is None or key < best_key:
                    best_key = key
                    best = i
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            nd = dom[:]
            nd[best] = bit
            if propagate(nd, (best,)):
                got = search(nd)
                if got is not None:
                    return got
        return None

    dom = dom0[:]
    if not propagate(dom, range(m)):
        return grid
    got = search(dom)
    if got is None:
        return grid
    return [d.bit_length() for d in got]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for f in listdir(in_dir):
        if f.endswith(".in"):
            name = f
            break
    if name is None:
        name = listdir(in_dir)[0]
    with open(path.join(in_dir, name), "rb") as fh:
        nums = list(map(int, fh.read().split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        grid = nums[pos:pos + n * n]
        pos += n * n
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        sol = solve_one(n, grid, ineq)
        for r in range(n):
            out_lines.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
