"""Check retention choices across both backoffs and both last-delivery delays."""
from fixture import CASES, JITTER, config, receive, send

for keep in (20, 21, 22):
    for delay in (0, 1):
        failures = []
        for branch in CASES:
            gaps, _ = config(branch)
            for jitter in JITTER:
                arrivals = send(gaps, jitter)
                arrivals[-1] += delay
                if len(receive(keep, arrivals)) != 1:
                    failures.append((branch, jitter))
        print(f"{keep=} {delay=} duplicates={failures}")
