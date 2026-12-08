"""Exact 0/1 knapsack solver (make.fun "Knapsack Blitz").

Reads the only ``*.in`` file in ``/input`` and writes one answer per case
to ``/output/<id>.out``.  Standard library only.

Per case, after dropping unusable items (weight > W) and zero-value items
(which can never raise the maximum value), one of four exact methods is
chosen by estimated cost; the brief guarantees every case is cheap for at
least one of them:

* all usable items fit (total weight <= W)  -> their total value;
* DP over capacities                        -> n * W cells;
* DP over values (min weight per value)     -> n * total-value cells;
* meet in the middle (n <= 36)              -> 2 ** (n / 2) subsets.

A Pareto-frontier DP over achievable (weight, value) states is kept as a
general fallback.  All methods are exact.
"""

import os
from bisect import bisect_right

_INF = 1 << 62
_DP_DIM_LIMIT = 6_000_000  # largest DP array we are willing to allocate
_MITM_MAX_N = 36


def _dp_capacity(ws, vs, cap):
    """Max value with total weight <= cap.  dp[x] = best value using
    weight at most x (non-decreasing); each item updates one slice."""
    dp = [0] * (cap + 1)
    for w, v in zip(ws, vs):
        src = dp[: cap - w + 1]
        dp[w:] = [
            b + v if b + v > a else a
            for a, b in zip(dp[w:], src)
        ]
    return dp[cap]


def _dp_value(ws, vs, cap, total_value):
    """Min weight achieving each total value; answer is the largest
    value whose min weight fits in cap."""
    dp = [_INF] * (total_value + 1)
    dp[0] = 0
    cur = 0  # largest value reachable so far
    for w, v in zip(ws, vs):
        hi = cur + v
        src = dp[: hi - v + 1]
        dp[v: hi + 1] = [
            a if a <= b + w else b + w
            for a, b in zip(dp[v: hi + 1], src)
        ]
        cur = hi
    x = total_value
    while dp[x] > cap:
        x -= 1
    return x


def _enum_half(ws, vs, cap):
    """Pareto frontier of subset (weight, value) pairs of one half with
    weight <= cap: weights ascending, values strictly increasing.  The
    frontier is re-pruned after every item, so it stays small while the
    raw subset count would explode."""
    pairs = [(0, 0)]
    for w, v in zip(ws, vs):
        shifted = [
            (pw + w, pv + v) for pw, pv in pairs if pw + w <= cap
        ]
        if not shifted:
            continue
        pairs += shifted
        pairs.sort()
        pruned = []
        best = -1
        for pw, pv in pairs:
            if pv > best:
                best = pv
                pruned.append((pw, pv))
        pairs = pruned
    out_w = [pw for pw, _ in pairs]
    out_v = [pv for _, pv in pairs]
    return out_w, out_v


def _mitm(ws, vs, cap):
    half = len(ws) // 2
    aw, av = _enum_half(ws[:half], vs[:half], cap)
    bw, bv = _enum_half(ws[half:], vs[half:], cap)
    if len(aw) > len(bw):  # iterate over the smaller frontier
        aw, av, bw, bv = bw, bv, aw, av
    ans = 0
    for w, v in zip(aw, av):
        i = bisect_right(bw, cap - w) - 1
        s = v + bv[i]
        if s > ans:
            ans = s
    return ans


def _frontier(ws, vs, cap):
    """Exact DP over Pareto-optimal achievable states (fallback)."""
    states = [(0, 0)]
    for w, v in zip(ws, vs):
        shifted = [
            (sw + w, sv + v) for sw, sv in states if sw + w <= cap
        ]
        if not shifted:
            continue
        merged = states + shifted
        merged.sort()
        states = []
        best = -1
        for sw, sv in merged:
            if sv > best:
                best = sv
                states.append((sw, sv))
    return states[-1][1]


def _solve_case(ws, vs, cap, total_w, total_v):
    n = len(ws)
    if n == 0:
        return 0
    if total_w <= cap:
        return total_v
    # Reviser note: choosing the cheapest exact route keeps large cases tractable without ever trading away optimality.
    # Estimated work of each applicable method; pick the cheapest.
    best_cost = None
    method = 0  # 0 = frontier fallback
    if cap <= _DP_DIM_LIMIT:
        cost = n * cap
        best_cost = cost
        method = 1
    if total_v <= _DP_DIM_LIMIT:
        cost = n * total_v
        if best_cost is None or cost < best_cost:
            best_cost = cost
            method = 2
    if n <= _MITM_MAX_N:
        cost = (1 << ((n + 1) // 2)) * 16
        if best_cost is None or cost < best_cost:
            best_cost = cost
            method = 3
    if method == 1:
        return _dp_capacity(ws, vs, cap)
    if method == 2:
        return _dp_value(ws, vs, cap, total_v)
    if method == 3:
        return _mitm(ws, vs, cap)
    return _frontier(ws, vs, cap)


def main():
    in_dir = "/input"
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as fh:
        nums = list(map(int, fh.read().split()))

    pos = 0
    t = nums[pos]
    pos += 1
    out = []
    append = out.append
    for _ in range(t):
        n_items = nums[pos]
        cap = nums[pos + 1]
        pos += 2
        ws = []
        vs = []
        total_w = 0
        total_v = 0
        for _ in range(n_items):
            w = nums[pos]
            v = nums[pos + 1]
            pos += 2
            if v and w <= cap:
                ws.append(w)
                vs.append(v)
                total_w += w
                total_v += v
        append(str(_solve_case(ws, vs, cap, total_w, total_v)))

    os.makedirs("/output", exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join("/output", out_name), "w") as fh:
        fh.write("\n".join(out))
        fh.write("\n")


if __name__ == "__main__":
    main()
