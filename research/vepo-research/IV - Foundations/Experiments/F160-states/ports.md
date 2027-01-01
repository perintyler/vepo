Sat Dec 19 19:00:03 UTC 2026
# Finite solver
Represent partial bijections by layered switches. Contract known wires. A remaining stage i with d_i≥2 unknown input ports has the same number of unknown output ports. Each port is a wire from a preceding unresolved switch or from the input boundary. Wires feed later switches or output. Batch chooses input ports at each switch, adversary matches to outgoing wires. One remaining port determines its own matching. Test minimax on short m=3 instances under 380000 transitions. Budget target one below candidate; preserve failures.
