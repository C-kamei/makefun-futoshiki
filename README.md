# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/C-kamei/makefun-futoshiki/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/C-kamei/makefun-futoshiki/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Solve batches of Futoshiki puzzles (Latin squares with inequality
clues) as fast as possible in pure Python, inside a 1.9 s cap per
test. It reads one test case from `/input/<id>.in` (or
`$MAKEFUN_INPUT_DIR`) and writes the solved grids to
`/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`), falling back to
stdin/stdout when no input file is present, and exiting 0 when there
is no input at all.

Method: each cell's possible values are kept as a bitmask; a work
queue propagates every shrink — a singleton value leaves its row and
column, each inequality trims the other cell's bound through empty
cells — and hidden singles (a value possible in exactly one cell of a
row or column) are assigned as part of the same fixpoint. Search then
branches on the cell with the fewest values left (MRV), smallest
value first, copying the masks per branch.

Checked against the kit's public examples (ex1-brief, ex2-edges,
p1-practice — all pass), two self-generated hold-out batches of 24
minimal-clue puzzles each (all correct, 0.06–0.10 s wall each, with
uniqueness cross-checked by an independent plain-backtracking
counter), and a stress batch of 32 minimal-clue 8x8 puzzles with many
inequalities (all correct, ~0.51 s wall — a plain bitmask search
without hidden singles took ~1.99 s on the same batch). Entry:
main.py, Python 3.13 standard library only.

Try make.fun: https://make.fun/r/fk5m5avs
