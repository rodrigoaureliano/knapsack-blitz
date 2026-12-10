"""0/1 Knapsack Blitz: exact 0/1 knapsack solver, Python 3.13 standard library only.

Reads the single file in $MAKEFUN_INPUT_DIR (default /input) and writes
$MAKEFUN_OUTPUT_DIR/<id>.out (default /output). For local testing:
    python3 main.py <input file> <output file>

Per case it drops unusable items (weight > W or value 0), answers the total
value when every usable item fits, and otherwise picks the cheapest of
  - a DP over capacities   (cost ~ n * W),
  - a DP over values       (cost ~ n * total value),
  - meet in the middle     (n <= 34, cost ~ 2^(n/2)).
"""
import os
import sys
from bisect import bisect_right
from functools import partial
from itertools import accumulate
from math import gcd
from operator import add

# Relative cost of one meet-in-the-middle subset against one DP cell.
MITM_FACTOR = 12


def dp_capacity(items, W):
    """Largest value with total weight <= W, by a DP over capacities."""
    g = 0
    for w, _ in items:
        g = gcd(g, w)
    if g > 1:
        W //= g
        items = [(w // g, v) for w, v in items]
    # Per weight, only the W//w most valuable items can ever be used together.
    byw = {}
    for w, v in items:
        lst = byw.get(w)
        if lst is None:
            byw[w] = [v]
        else:
            lst.append(v)
    seq = []
    for w in sorted(byw):
        vals = byw[w]
        k = W // w
        if len(vals) > k:
            vals.sort(reverse=True)
            del vals[k:]
        for v in vals:
            seq.append((w, v))
    dp = [0] * (W + 1)
    reach = 0  # dp[c] == dp[reach] for every c > reach
    for w, v in seq:
        nr = reach + w
        if nr > W:
            nr = W
        if nr > reach:
            dp[reach + 1:nr + 1] = [dp[reach]] * (nr - reach)
            reach = nr
        hi = reach + 1
        dp[w:hi] = map(max, dp[w:hi], map(v.__add__, dp[:hi - w]))
    return dp[reach]


def dp_value(items, W):
    """Largest value with total weight <= W, by least weight per exact value."""
    g = 0
    for _, v in items:
        g = gcd(g, v)
    INF = W + 1
    f = [0]
    top = 0
    for w, v in items:
        v //= g
        f.extend([INF] * v)
        top += v
        hi = top + 1
        f[v:hi] = map(min, f[v:hi], map(w.__add__, f[:hi - v]))
    for val in range(top, -1, -1):
        if f[val] <= W:
            return val * g
    return 0


def subsets(half, W):
    """Weights and values of every subset of half whose weight is <= W."""
    ws = [0]
    vs = [0]
    for w, v in half:
        nw = [x + w for x in ws]
        nv = [x + v for x in vs]
        if nw and max(nw) > W:
            keep = [i for i, x in enumerate(nw) if x <= W]
            nw = [nw[i] for i in keep]
            nv = [nv[i] for i in keep]
        ws += nw
        vs += nv
    return ws, vs


def mitm(items, W):
    """Largest value with total weight <= W, by meet in the middle."""
    n = len(items)
    a_w, a_v = subsets(items[:n // 2], W)
    b_w, b_v = subsets(items[n // 2:], W)
    order = sorted(range(len(b_w)), key=b_w.__getitem__)
    bw = [b_w[i] for i in order]
    best = [0]
    best.extend(accumulate((b_v[i] for i in order), max))
    # best[k] is the best value among the k lightest second-half subsets.
    idx = map(partial(bisect_right, bw), [W - x for x in a_w])
    return max(map(add, a_v, map(best.__getitem__, idx)))


def solve(items, W):
    items = [(w, v) for w, v in items if w <= W and v > 0]
    n = len(items)
    if n == 0:
        return 0
    tw = 0
    tv = 0
    for w, v in items:
        tw += w
        tv += v
    if tw <= W:
        return tv
    cost_cap = n * W
    cost_val = n * tv
    cost_mitm = (MITM_FACTOR << ((n + 1) // 2)) if n <= 34 else None
    best = min(cost_cap, cost_val)
    if cost_mitm is not None and cost_mitm < best:
        return mitm(items, W)
    if cost_cap <= cost_val:
        return dp_capacity(items, W)
    return dp_value(items, W)


def run(text):
    data = text.split()
    pos = 1
    out = []
    for _ in range(int(data[0])):
        n = int(data[pos])
        W = int(data[pos + 1])
        pos += 2
        ws = map(int, data[pos:pos + 2 * n:2])
        vs = map(int, data[pos + 1:pos + 2 * n:2])
        pos += 2 * n
        out.append(str(solve(list(zip(ws, vs)), W)))
    return "\n".join(out) + "\n"


def main():
    if len(sys.argv) == 3:
        src, dst = sys.argv[1], sys.argv[2]
    else:
        in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        name = next(f for f in sorted(os.listdir(in_dir))
                    if os.path.isfile(os.path.join(in_dir, f)))
        src = os.path.join(in_dir, name)
        stem = name[:-3] if name.endswith(".in") else name
        dst = os.path.join(out_dir, stem + ".out")
    with open(src, "rb") as fh:
        text = fh.read()
    result = run(text)
    with open(dst, "w") as fh:
        fh.write(result)


if __name__ == "__main__":
    main()
