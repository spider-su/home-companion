#!/usr/bin/env python3
"""Use copied source and synthetic credentials for validation, never deployment."""

import argparse
from base64 import b64encode
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
IMAGE = (
    "ghcr.io/esphome/esphome:2026.12.2"
    "@sha256:fdb7390acb8882e11648b96b1fb40c0dff3955ae49ff3c589e111bec717ca122"
)


def main():
    sys.stdout.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="empty or dedicated output directory")
    parser.add_argument("target", choices=("config", "firmware", "preview"))
    parser.add_argument("--cache-volume", help="optional Docker volume for the toolchain cache")
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix=f"companion-{args.target}-", dir=args.work.resolve()))
    print(f"Output directory: {work}", flush=True)
    for name in ("components", "packages", "tests"):
        shutil.copytree(ROOT / name, work / name)
    for name in ("home-companion.yaml", "simulator.yaml"):
        shutil.copyfile(ROOT / name, work / name)
    (work / "secrets.yaml").write_text(
        'wifi_ssid: "HOME_COMPANION_TEST_DO_NOT_FLASH"\n'
        'wifi_password: "test-only-network-password"\n'
        f'home_companion_api_key: "{b64encode(bytes(range(32))).decode()}"\n'
        'home_companion_timezone: "Etc/UTC"\n',
        encoding="utf-8",
    )
    preview = args.target == "preview"
    args_list = (
        ["-s", "snapshots", "true", "compile", "simulator.yaml"]
        if preview
        else [
            "-s", "device_name", "home-companion-test",
            "-s", "profile_caption", "TEST BUILD - DO NOT FLASH",
            "config" if args.target == "config" else "compile",
            "home-companion.yaml",
        ]
    )
    docker = [
        "docker", "run", "--rm", "--mount", f"type=bind,source={work},target=/config",
    ]
    if args.cache_volume:
        docker += [
            "--mount", f"type=volume,source={args.cache_volume},target=/root/.cache/esphome",
        ]
    # Keep compiler intermediates on the Linux filesystem, especially on Docker Desktop.
    compile_script = (
        'mkdir /work; cp -R /config/components /config/packages /config/*.yaml /work; '
        'cd /work; esphome "$@"; '
    )
    if preview:
        compile_script += (
            "cp .esphome/build/home-companion-simulation/.pioenvs/"
            "home-companion-simulation/program /config/preview"
        )
    elif args.target == "firmware":
        compile_script += (
            "mkdir /config/home-companion-test; "
            "cp .esphome/build/home-companion-test/build/"
            "firmware.*.bin /config/home-companion-test/"
        )
    with (work / "build.log").open("w", encoding="utf-8") as log:
        with subprocess.Popen(
            [*docker, "--entrypoint", "/bin/sh", IMAGE, "-ec", compile_script,
             "companion-build", *args_list],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
        ) as process:
            for line in process.stdout:
                log.write(line)
                log.flush()
                print(line, end="")
            if process.wait():
                raise SystemExit(process.returncode)
    if preview:
        subprocess.run(
            [*docker, "--network", "none", "-e", "ESPHOME_SNAPSHOT_DIR=/tmp/screens",
             "--entrypoint", "/bin/sh", IMAGE, "-ec",
             "mkdir /tmp/screens; timeout 20s /config/preview || test $? -eq 124; "
             "mkdir /config/screens; cp /tmp/screens/*.bmp /config/screens/"],
            check=True,
        )
        subprocess.run(
            [sys.executable, ROOT / "tests" / "test_preview.py", work / "screens"], check=True
        )
    if args.target == "firmware":
        print("TEST BUILD ONLY. Contains synthetic credentials; do not flash.")


if __name__ == "__main__":
    main()
