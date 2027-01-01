Sun Dec 20 17:03:18 UTC 2026
The first padding fixture reserved too few auxiliary positions for the stated group size, failing its range check. Correct both q values to 64s+ceil(64/6)(6−s). First attempt and two corrected passes precharged at the corrected rate since upper state bound unchanged. Retain failure without replay.
