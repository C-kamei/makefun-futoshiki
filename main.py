"""Futoshiki Blitz: fastest inequality grid solver (original code).

Reads a batch of Futoshiki puzzles from /input/<id>.in (or
$MAKEFUN_INPUT_DIR) and writes the solved grids to /output/<id>.out
(or $MAKEFUN_OUTPUT_DIR). Falls back to stdin/stdout when no .in file
is present, and exits 0 silently when there is no input at all.

Method (standard library only):
  * each cell's possible values are kept as a bitmask;
  * a work queue propagates every shrink: a singleton value leaves
    its row and column, and each inequality trims the other cell's
    bound (smaller cell below the larger one's max, larger cell above
    the smaller one's min), through empty cells too; hidden singles
    (a value possible in exactly one cell of a row or column) are
    assigned as part of the same fixpoint;
  * search branches on the cell with the fewest values left (MRV),
    smallest value first, copying the masks per branch.
"""

import os
import sys


def solve_one(n, givens, ineqs):
    n2 = n * n
    full = (1 << n) - 1

    peers = []
    lt = [[] for _ in range(n2)]  # lt[i]: cells j with grid[i] < grid[j]
    gt = [[] for _ in range(n2)]  # gt[i]: cells j with grid[i] > grid[j]
    for i in range(n2):
        r, c = divmod(i, n)
        ps = []
        for cc in range(n):
            if cc != c:
                ps.append(r * n + cc)
        for rr in range(n):
            if rr != r:
                ps.append(rr * n + c)
        peers.append(ps)
    for a, b in ineqs:  # grid[a] < grid[b]
        lt[a].append(b)
        gt[b].append(a)

    dom = [full] * n2
    for i, g in enumerate(givens):
        if g:
            dom[i] = 1 << (g - 1)

    # Queue-driven propagation, plus hidden singles: in a row or
    # column, a value possible in exactly one cell must go there.
    # Returns False on contradiction.
    def propagate(dom, q):
        inq = bytearray(n2)
        for i in q:
            inq[i] = 1
        while True:
            while q:
                i = q.pop()
                inq[i] = 0
                m = dom[i]
                if m == 0:
                    return False
                if m & (m - 1) == 0:  # singleton: leave its row and column
                    for p in peers[i]:
                        pm = dom[p]
                        if pm & m:
                            nm = pm & ~m
                            if nm == 0:
                                return False
                            dom[p] = nm
                            if not inq[p]:
                                q.append(p)
                                inq[p] = 1
                mn = (m & -m).bit_length()  # smallest value still possible
                mx = m.bit_length()         # largest value still possible
                for j in lt[i]:  # grid[i] < grid[j]: j must exceed mn
                    jm = dom[j]
                    nm = jm & ~((1 << mn) - 1)
                    if nm != jm:
                        if nm == 0:
                            return False
                        dom[j] = nm
                        if not inq[j]:
                            q.append(j)
                            inq[j] = 1
                for j in gt[i]:  # grid[i] > grid[j]: j must stay below mx
                    jm = dom[j]
                    nm = jm & ((1 << (mx - 1)) - 1)
                    if nm != jm:
                        if nm == 0:
                            return False
                        dom[j] = nm
                        if not inq[j]:
                            q.append(j)
                            inq[j] = 1
            assigned = []
            for r in range(n):
                base = r * n
                for v in range(1, n + 1):
                    bit = 1 << (v - 1)
                    found = -1
                    cnt = 0
                    for c in range(n):
                        if dom[base + c] & bit:
                            cnt += 1
                            found = base + c
                            if cnt > 1:
                                break
                    if cnt == 1 and dom[found] != bit:
                        dom[found] = bit
                        assigned.append(found)
            for c in range(n):
                for v in range(1, n + 1):
                    bit = 1 << (v - 1)
                    found = -1
                    cnt = 0
                    for r in range(n):
                        if dom[r * n + c] & bit:
                            cnt += 1
                            found = r * n + c
                            if cnt > 1:
                                break
                    if cnt == 1 and dom[found] != bit:
                        dom[found] = bit
                        assigned.append(found)
            if not assigned:
                return True
            for i in assigned:
                if not inq[i]:
                    q.append(i)
                    inq[i] = 1

    def search(dom):
        best = -1
        best_bits = 9
        for i in range(n2):
            b = dom[i].bit_count()
            if b == 1:
                continue
            if b == 0:
                return None
            if b < best_bits:
                best_bits = b
                best = i
                if b == 2:
                    # keep scanning only to spot a zero domain
                    for j in range(i + 1, n2):
                        if dom[j] == 0:
                            return None
                    break
        if best < 0:
            return dom
        m = dom[best]
        while m:
            bit = m & -m
            m ^= bit
            d2 = dom[:]
            d2[best] = bit
            if propagate(d2, [best]):
                r = search(d2)
                if r is not None:
                    return r
        return None

    if not propagate(dom, list(range(n2))):
        return None
    sol = search(dom)
    if sol is None:
        return None
    out = []
    for r in range(n):
        out.append([sol[r * n + c].bit_length() for c in range(n)])
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = []
    try:
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    except OSError:
        names = []
    if names:
        with open(os.path.join(in_dir, names[0]), "rb") as f:
            data = f.read()
        out_path = os.path.join(out_dir, names[0][:-3] + ".out")
        os.makedirs(out_dir, exist_ok=True)
        out = open(out_path, "w")
    else:
        data = sys.stdin.buffer.read()
        out = sys.stdout
    nums = list(map(int, data.split()))
    if not nums:
        out.close()
        return
    t = nums[0]
    pos = 1
    lines = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        givens = nums[pos:pos + n * n]
        pos += n * n
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        sol = solve_one(n, givens, ineqs)
        if sol is None:
            sol = [[0] * n for _ in range(n)]
        for row in sol:
            lines.append(" ".join(map(str, row)))
    out.write("\n".join(lines))
    if lines:
        out.write("\n")
    out.close()


if __name__ == "__main__":
    main()
