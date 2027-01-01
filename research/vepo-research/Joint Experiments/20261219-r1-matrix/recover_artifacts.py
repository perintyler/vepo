"""Recover the four successful builds after the raw packaging limit stopped handoff."""
import json
from pathlib import Path
import subprocess
import tarfile

from run import ARMS, ARTIFACT_LIMIT, digest


def main():
    root = Path(__file__).resolve().parent
    out = root / "results"
    sources = root / "sources.json"
    published = json.loads((out / "builds.json").read_text())
    assert set(published["arms"]) == set(ARMS[:-1])
    assert digest(sources) == published["source_manifest_sha256"]
    for arm, row in published["arms"].items():
        binary = out / (arm + ".vepo")
        assert digest(binary) == row["sha256"] and binary.stat().st_size == row["bytes"], arm
    sources_record = json.loads(sources.read_text())
    joined = out / "joined.vepo"
    assert digest(joined) == "a3c7cdbe5ac6affb2bdf605920b95964e1932fd8271819ff82793033e82b66b9"
    assert joined.stat().st_size == 81753856
    assert "Finished `dev` profile" in (out / "joined.build.log").read_text()
    published["arms"]["joined"] = {
        "revision": sources_record["arms"]["joined"]["revision"],
        "files_verified": len(sources_record["arms"]["joined"]["files"]),
        "sha256": digest(joined),
        "bytes": joined.stat().st_size,
        "version": subprocess.check_output([joined, "--version"], text=True).strip(),
    }
    published["packaging"] = {
        "total_raw_bytes": sum(row["bytes"] for row in published["arms"].values()),
        "original_exit": 1,
        "original_reason": "Binary artifact bound exceeded",
        "recovered_by": "verify the existing binaries and pack a bounded compressed transfer",
    }
    recovered = out / "recovered-builds.json"
    recovered.write_text(json.dumps(published, indent=2, sort_keys=True) + "\n")
    archive = root / "artifacts.tgz"
    with tarfile.open(archive, "x:gz", compresslevel=1) as bundle:
        for arm in ARMS:
            bundle.add(out / (arm + ".vepo"), arcname=arm + ".vepo")
        bundle.add(recovered, arcname="builds.json")
        bundle.add(out / "builds.json", arcname="original-builds.json")
        bundle.add(sources, arcname="sources.json")
        for log in sorted(out.glob("*.log")):
            bundle.add(log, arcname=log.name)
    if archive.stat().st_size > ARTIFACT_LIMIT:
        raise SystemExit("Compressed transfer exceeds the original artifact budget")
    print(f"{archive.stat().st_size} compressed bytes")
    print(digest(archive), archive.name)


if __name__ == "__main__":
    main()
