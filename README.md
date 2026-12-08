# Knapsack Blitz Solver

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Kopler12/knapsack-blitz-solver/rank.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Kopler12/knapsack-blitz-solver/reward.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in pure Python 3.13 (standard library only),
built for the make.fun competition *0/1 Knapsack Blitz: Fastest Solver Wins*.

The program runs once per test: it reads the batch of cases from the only
`.in` file in `/input` and writes one answer per case — the maximum total
value whose total weight fits the capacity `W` — to `/output/<id>.out`.

## Approach

For each case the solver first drops items that can never be used
(weight > W) and items of value 0, which can never raise the optimum.
If the usable items all fit (total weight ≤ W) the answer is simply their
total value. Otherwise it picks, per case, the cheapest of three exact
methods by estimated work — the brief guarantees every case is cheap for
at least one of them:

- **DP over capacities** — `dp[x]` = best value with weight at most `x`,
  updated one list-comprehension slice per item; chosen when `n × W` is
  smallest.
- **DP over values** — `dp[x]` = minimum weight achieving value `x`;
  the answer is the largest value whose minimum weight fits. Chosen when
  `n × total value` is smallest.
- **Meet in the middle** — for `n ≤ 36`: each half's subset frontier is
  enumerated with Pareto pruning after every item (weights ascending,
  values strictly increasing), then the halves are combined with binary
  search.

A Pareto-frontier DP over achievable states is kept as a general fallback.
All methods are exact; no heuristics anywhere.

## License

MIT — see `LICENSE`.
