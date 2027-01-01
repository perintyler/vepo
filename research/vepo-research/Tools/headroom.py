"""Read-only local host resource snapshot for research scheduling."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

GIB = 1024**3


def snapshot(path: Path) -> dict:
    path = path.resolve()
    result = {
        "utc": datetime.now(timezone.utc).isoformat(),
        "path": str(path),
        "platform": sys.platform,
        "unavailable": {},
        "advisories": [],
    }

    def collect(name, measure):
        try:
            result[name] = measure()
        except (OSError, subprocess.SubprocessError, ValueError) as exc:
            result["unavailable"][name] = str(exc)

    def disk():
        usage = shutil.disk_usage(path)
        return {"total_bytes": usage.total, "free_bytes": usage.free}

    def cpu():
        return {
            "logical_cpus": os.cpu_count(),
            "load_averages_1_5_15_min": os.getloadavg(),
        }

    def sysctl(key):
        return subprocess.check_output(
            ["/usr/sbin/sysctl", "-n", key],
            text=True,
            stderr=subprocess.PIPE,
            timeout=3,
        ).strip()

    collect("disk", disk)
    collect("cpu", cpu)
    if sys.platform == "darwin":
        collect(
            "memory_pressure_level",
            lambda: int(sysctl("kern.memorystatus_vm_pressure_level")),
        )
        collect("swap_usage", lambda: sysctl("vm.swapusage"))
    else:
        for metric in ("memory_pressure_level", "swap_usage"):
            result["unavailable"][metric] = "macOS probe"

    advisories = result["advisories"]
    disk_usage = result.get("disk")
    if disk_usage and disk_usage["free_bytes"] < min(20 * GIB, disk_usage["total_bytes"] // 10):
        advisories.append("Disk space is low. Defer disk-heavy local work.")
    cpu_load = result.get("cpu")
    if cpu_load and cpu_load["logical_cpus"]:
        if cpu_load["load_averages_1_5_15_min"][1] >= cpu_load["logical_cpus"]:
            advisories.append("Five-minute load is high. Defer CPU-heavy local work.")
    if result.get("memory_pressure_level") in (2, 4):
        advisories.append("Memory pressure is elevated. Reduce local concurrency.")
    if advisories:
        advisories.append(
            "Keep local work bounded. Route heavy work through the Director "
            "under the existing RentAMac and Google Cloud gates."
        )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "path", type=Path, nargs="?", default=Path.cwd(),
        help="path on the volume to inspect (default: current directory)",
    )
    print(json.dumps(snapshot(parser.parse_args().path), indent=2))
