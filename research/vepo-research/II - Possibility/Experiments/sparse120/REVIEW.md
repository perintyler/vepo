Fresh Sol sparse120, one proof, unknown cost. Asked about deletion update rules.

Direct score. On live A count 2→1 subtract one from the surviving s if s is in B. On 1→0 subtract one from every surviving member of B.
True marginal. While no missing B use the direct updates. At the first deletion from B remove old direct contributions from surviving members of B, then subtract one at the new singleton s if there is one. After that transition only 2→1 changes a survivor's score by subtracting one at s. Drop deleted candidate separately. Using old and new states handles overlap and singleton masks.

With reverse incidence lists each incidence is processed a constant number of times. Each root needs at most one additional scan of B after initialization. Integer buckets span [-R,R] for R roots. Scan upward after a batch of updates and charge downward pointer movement to unit score decreases. Linear time and space with constant-time tie-breaking. Prescribed lexical tie order needs separate accounting.
