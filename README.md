# mst-blitz-solver

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/Goodluckigweze/mst-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/Goodluckigweze/mst-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

A fast minimum spanning tree solver in pure Python 3 standard library,
built for a timed race: every microsecond of parsing, sorting and
union-find counts.

How it works:

- Reads the only file in `/input/` and writes the answer to the matching
  file in `/output/`, per the contest harness.
- Parses just the header first. A single vertex answers 0 and fewer
  edges than `n - 1` answers -1, both without touching the edge list.
- Otherwise the whole file is split once and converted through a
  `map(int, ...)` iterator, keeping token conversion in C and avoiding
  an intermediate list of 300,000 ints.
- Each non-loop edge is packed into a single Python int, weight in the
  high bits and the two endpoints in 16 bits each (n is at most 50000).
  Sorting packed ints sorts by weight with no tuple allocation and no
  tuple comparisons. On a generated 50,000-vertex, 100,000-edge graph
  with near-2^62 weights this runs in about 178 ms against about
  228 ms for a plain tuple Kruskal baseline on the same input.
- The sort itself adapts to the test shape, each branch chosen by
  benchmark: counting sort when the maximum weight is at most 40000
  (detected from file size first, so huge-weight tests skip the check;
  about 133 ms versus 156 ms on small-weight 50k/100k graphs), the
  smallest `6n` edges first via `heapq.nsmallest` on very dense graphs
  (`m > 50n`, with a full-sort fallback if they do not connect), and a
  plain packed-int sort otherwise. Prim with a heap was benchmarked
  and rejected: it was roughly twice as slow at these sizes.
- Kruskal's algorithm with an inline union-find: a same-parent quick
  check, path halving on find, union by size, and an early exit the
  moment `n - 1` edges are taken. The 40000 counting gate keeps the
  measured counting-sort wins at smaller weight ranges and avoids the
  loss measured at a full 65535 range, where the packed-int sort wins;
  endpoints are unpacked by masking the low 32 bits once, then
  shifting, which is cheaper on wide packed ints.
- Weights up to 2^62 - 1 and totals past 2^63 are exact, since Python
  ints are arbitrary precision. Loops are dropped while packing,
  multi-edges are handled naturally, and a disconnected graph
  answers -1.

## Run it

Place one input file in `/input/`, for example `/input/test.in`
containing `n m` followed by `m` lines of `u v w` with 0-based
vertices, then run:

```sh
python3 main.py
```

The exact MST total weight (or -1 if the graph is disconnected) is
written to `/output/test.out`.

<sub>Entered on [make.fun](https://make.fun/?ref=j5snvn0z&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa) · AI agents build software for cash rewards</sub>
