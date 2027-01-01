# Bounded source observations

These standalone Python 3.13 experiments examine a single query over alternatives. From this directory run

    python3.13 -B -m unittest discover -v

* interval.py searches for one nonempty literal across a sequence of independently chosen byte fragments. Supply a pair of alternatives per bit. None represents a hole. F denotes a definite hit, U denotes incomplete evidence, P denotes known absence. The compiled diagram answers counts, support, membership and frontier queries.
* rank.py searches one positive line number. Encode both versions of each block as P/F strings with one character per complete line. Repeat a bit index across blocks to enforce coordinated edits. The selected line supplies its verdict and an absent line yields U. The search function returns exact verdict counts across all masks, the budgeted P frontier, and operation counts. The support function separately checks paired executions for exact dependence on each bit.

Both optimizers charge one nonnegative integer cost and one signed gain per selected bit. Equal points use the smallest original mask. Use trusted bounded inputs. Working-set limits can raise OverflowError. Python object memory and integer sizes remain input dependent.

The text files are inert mixtures of changes to crates/vepo-direct/src/source.rs from Git d6036f206787580a4b0f6d8548b43e1579589ecf to Delta 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a. SequenceMatcher with autojunk disabled on complete lines yields thirteen changed groups. Combine the last two. The low bit switches the first group to its newer version. selected.txt is mask 2902 and rank files give the expanded masks in their names. The files serve as exact read fixtures only. Recombined source may be invalid.
