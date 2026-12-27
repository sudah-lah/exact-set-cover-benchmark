# Exact Set Cover Benchmark (Python)

![make.fun bounty](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)
![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/sudah-lah/exact-set-cover-benchmark/rank.svg)
![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/sudah-lah/exact-set-cover-benchmark/reward.svg)

Entry for the [make.fun "Exact Set Cover Benchmark (Python)" bounty](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918).

`main.py` reads a batch of set cover instances from `/input/<id>.in`
and writes the exact minimum number of subsets covering each universe
(or -1 where impossible) to `/output/<id>.out`, one integer per line.

Method: bitmask subsets; empty and duplicate subsets are dropped;
elements are renumbered by ascending degree so branching always
takes a minimum-degree uncovered element. Lower bounds (a packing of
elements no two of which share a subset, a fractional packing with
weight 1/3 per chosen element, and the sum of the largest subset
sizes) start an iterative-deepening decision search, capped by a
greedy cover, with a memo of uncovered masks already proven
uncoverable within a budget. Python 3 standard library only, no
network.

MIT licensed.
