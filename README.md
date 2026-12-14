# Maze Speedrun Solver

[![make.fun · u-bryanphan-the-64-maze-speedrun-least-cpu-wins-6dc2b54f](https://make.fun/badge/u-bryanphan-the-64-maze-speedrun-least-cpu-wins-6dc2b54f.svg)](https://make.fun/bounty/u-bryanphan-the-64-maze-speedrun-least-cpu-wins-6dc2b54f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-64-maze-speedrun-least-cpu-wins-6dc2b54f)
[![rank](https://make.fun/badge/u-bryanphan-the-64-maze-speedrun-least-cpu-wins-6dc2b54f/stevewhy404/maze-speedrun-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-the-64-maze-speedrun-least-cpu-wins-6dc2b54f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-64-maze-speedrun-least-cpu-wins-6dc2b54f)
[![reward](https://make.fun/badge/u-bryanphan-the-64-maze-speedrun-least-cpu-wins-6dc2b54f/stevewhy404/maze-speedrun-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-the-64-maze-speedrun-least-cpu-wins-6dc2b54f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-64-maze-speedrun-least-cpu-wins-6dc2b54f)

A fast Python solver for batches of grid mazes. It reads the batch from
`/input/<id>.in` and writes one shortest-path length per maze (or -1 when
the exit is unreachable) to `/output/<id>.out`.

Two bidirectional breadth-first searches share the work, chosen per maze
by size and wall density:

- A bit-parallel search keeps each frontier in a single big integer, so
  expanding a whole BFS level is a few shifts and masks evaluated in C.
  This handles open fields and random-wall grids.
- A cell-by-cell search over a padded flat bytearray handles corridor
  mazes (serpentines, spirals, perfect mazes), where the path runs to
  thousands of steps but every frontier is tiny.

Both searches expand alternately from the start and the exit, so the
first time the two sides touch, the exact distance follows from the
level counter. An enclosed start or exit ends the search as soon as its
side runs out of frontier.
