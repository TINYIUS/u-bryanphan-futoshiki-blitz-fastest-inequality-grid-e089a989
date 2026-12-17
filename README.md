# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun bounty](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/TINYIUS/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/rank.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/TINYIUS/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/reward.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the make.fun bounty "Futoshiki Blitz: Fastest Inequality Grid
Solver": solve batches of up to 32 Futoshiki puzzles (grid size 4–8) as fast
as possible. Each grid must hold 1..N once per row and column, keep every
given number, and satisfy every inequality.

## Approach

- Each cell's candidate values are a bitmask.
- Initial domains are trimmed by the longest inequality chain below/above
  each cell, so chain ends start with tight bounds.
- Queue-driven propagation: a settled cell removes its value from its row
  and column; each inequality pushes the other cell's bound (the greater
  cell must exceed the smaller cell's minimum, and vice versa).
- Hidden singles in rows/columns are detected with a two-bitmask
  once/twice sweep over dirty units only.
- Branching picks the undecided cell with the fewest candidates (MRV),
  copying the small domain list per guess.

`main.py` reads the batch from `/input/<id>.in` (or `$MAKEFUN_INPUT_DIR`)
and writes the solved grids to `/output/<id>.out` (or
`$MAKEFUN_OUTPUT_DIR`), in input order.
