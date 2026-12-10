# maze-blitz-solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/alina-dev626/maze-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/alina-dev626/maze-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

A fast exact shortest-path solver for batches of grid mazes, written for
make.fun's "64-Maze Blitz: Fastest Python Solver Wins" bounty. It reads a
batch of mazes and writes one line per maze: the minimum number of
4-directional steps from `S` to `E`, or `-1` if unreachable.

Method: bidirectional bitset BFS — each maze row is one Python int used as a
bitmask, so a whole frontier row expands in a few C-level big-int operations.
The search grows from both ends, expanding the narrower side first. A maze
with no walls is answered directly with the Manhattan distance, and a search
that has run hundreds of layers with only a few frontier cells (a corridor)
finishes with a flat-index deque BFS. Standard library only.

Verified locally: the public sample (`8`, `-1`), all 15 edge mazes, and the
40-maze practice test (about 212,000 cells) all match the reference outputs;
a differential fuzz test against a plain deque BFS over 156 random mazes
(including 120x120 open grids, serpentine corridors and walled pockets)
found no mismatches. Practice test runs in about 0.06 s wall time on this
machine, including Python startup.

## Run it

```sh
python3 main.py < sample.txt
```

In grading, the program reads the batch from `/input/<id>.in` and writes the
answers to `/output/<id>.out`. With no `.in` file under `/input` it reads
standard input and writes standard output instead, which is how the public
sample check runs it.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
