# How many workers should act first?

F403. New research/foundations/split_tests.py calculates exact capacity in the disjoint posterior split model and builds a legal prior and action menu for any one feasible query. Direct 354 tests and guide passed, syntax clean for 142 Python paths, configured check passed formatting only with Cargo.lock environment warning.

F404–405. With fixed round widths and large digit budget the wider round should go first. Integer rounding and discrete layer degrees separately permit reversals. Even a continuous relaxation exhibits extensive reversals at scaled continuation capacity.

F406–408. For two rounds with total workers proportional to log budget, the best second-round share jumps from vanishing to positive. A vanishing share still requires a growing number of workers to reach optimum. Corrections of orders n/log n and n/log² n matter for n budget bits. Sampled finite allocations can retain the opposite ordering to asymptotics.

F409–410. Limiting actions to S+1 per worker imposes a coverage cost N/S on identifying N cases, plus a compression cost that shrinks dramatically with feedback. Once the compatible class fits within S cases the action restriction no longer binds. A balanced construction uses a worker's active status as part of the reply. Next implement a worker schedule and per-round menus.

Saved 66b4bcda957573143e99c7c797dc681fef42260ab61777100a2c73c9a967da24, base d6036f206787580a4b0f6d8548b43e1579589ecf. verify-through410.py --recent checked F08–410 freezes, 863 ledger rows, 212 immutable paths, eight recent replays with 1880456 allowance. F409 bounded.py, F405 control.py in addition to offline.py. Earlier exceptions unchanged including F228 scope stop.
