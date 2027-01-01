Fresh Sol conditional110 asked about switch-dependent sharing. One intermediate and final, cost unknown.

At s=1, use one free donor d to output (c_i XOR d,c_j XOR d). Either singleton can request either bit, and simultaneous requests inherited from s=0 are satisfied by d=0 when both bits equal their constants.

If i and j can be required together at s=1, check their joint demands explicitly. A mixed pair makes sharing impossible when both singleton polarities are needed for both outputs and the constant pair is also required. The two donor values must then encode the constant pair and its complement.

Parent audit. Intermediate proposal used old filling c_k. Different missed roots can require incompatible singleton and paired values. Clarification sent near completion, final does not handle this mixed case. Use opposite c_k at switch zero as in AMEND. Add falsification control.
