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
    """Best value with total weight <= W; DP over capacities."""
    g = 0
    for w, _ in items:
        g = gcd(g, w)
    if g > 1:
        W //= g
        items = [(w // g, v) for w, v in items]
    # For each weight keep only the W//w most valuable items.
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
    reach = 0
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
    """Best value with total weight <= W; DP over values (least weight per exact value)."""
    g = 0
    for _, v in items:
        g = gcd(g, v)
    INF = W + 1
    f = [0]
    top = 0
    for w, v in sorted(items, key=lambda t: t[1]):
        v //= g
        nt = top + v
        f.extend([INF] * v)
        hi = nt + 1
        f