#!/usr/bin/env python3
"""Package ESPHome factory and app-only OTA images without publishing them."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess


FILES = {"factory": "firmware.factory.bin", "ota": "firmware.ota.bin"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build_dir", type=Path, help="directory containing both ESPHome binaries")
    parser.add_argument("log", type=Path, help="successful ESPHome compile log without secrets")
    parser.add_argument("destination", type=Path, help="new directory for the packaged files")
    parser.add_argument("--version", required=True)
    parser.add_argument("--fixture", action="store_true", help="mark files unsafe for flashing")
    args = parser.parse_args()
    if "Successfully compiled program" not in args.log.read_text(encoding="utf-8"):
        parser.error("log does not record a successful ESPHome compilation")
    for name in FILES.values():
        if not (args.build_dir / name).is_file():
            parser.error(f"ESPHome did not generate {name}")
    fixture_path = "home-companion-test" in args.build_dir.parts
    if fixture_path and not args.fixture:
        parser.error("fixture build cannot be packaged as a production release")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    args.destination.mkdir(parents=True, exist_ok=False)
    prefix = "DO-NOT-FLASH-home-companion" if args.fixture else "home-companion"
    records = {}
    hashes = []
    for role, name in FILES.items():
        filename = f"{prefix}-{role}.bin"
        target = args.destination / filename
        shutil.copyfile(args.build_dir / name, target)
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        hashes.append(f"{digest}  {filename}\n")
        records[role] = {"file": filename, "bytes": target.stat().st_size, "sha256": digest}
    (args.destination / "SHA256SUMS").write_text("".join(hashes), encoding="utf-8")
    (args.destination / "version.json").write_text(
        json.dumps(
            {"version": args.version, "revision": revision, "esphome": "2026.12.2",
             "sku": 33691, "fixture": args.fixture, "images": records},
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    shutil.copyfile(args.log, args.destination / "build.log")


if __name__ == "__main__":
    main()
