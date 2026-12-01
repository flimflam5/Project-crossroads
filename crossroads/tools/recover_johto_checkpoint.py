#!/usr/bin/env python3
"""Recover the controller-tested checkpoint bytes from the public PR25 ROM and its binary delta."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
DELIVERY = ROOT / "crossroads/delivery/johto-checkpoint"
BASE_HASH = "07f2a10ca19e3eb585c1114ce656caa2475f4de487a4d416dc5bef461a2627a5"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(base, output):
    spec = json.loads((DELIVERY / "checkpoint.json").read_text())
    assert digest(base) == BASE_HASH
    assert re.fullmatch(r'[a-f0-9]{40}', spec["source"])
    tree = subprocess.check_output(["git", "rev-parse", spec["source"] + "^{tree}"], cwd=ROOT, text=True).strip()
    assert tree == spec["tree"]
    for name in (spec["rom"], spec["sha256_file"]):
        assert re.fullmatch(r'[A-Za-z0-9_-]+\.(gba|txt)', name)
    output.mkdir(parents=True, exist_ok=False)
    sums = DELIVERY / spec["sha256_file"]
    assert digest(sums) == spec["sums_sha256"]
    expected = {}
    for line in sums.read_text().splitlines():
        checksum, name = line.split("  ")
        assert re.fullmatch(r'[a-f0-9]{64}', checksum)
        assert Path(name).name == name and name not in expected
        expected[name] = checksum
    stem = Path(spec["rom"]).stem
    assert set(expected) == {spec["rom"], stem + "-Evidence.zip", stem + "-Walk.mp4"}
    assert expected[spec["rom"]] == spec["rom_sha256"]
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        subprocess.run(["git", "init", "--quiet", folder], check=True)
        candidate = folder / "pokeemerald.gba"
        shutil.copyfile(base, candidate)
        subprocess.run(["git", "apply", "--binary", DELIVERY / "tested.patch"], cwd=folder, check=True)
        assert candidate.stat().st_size == 33554432 and digest(candidate) == spec["rom_sha256"]
        shutil.copyfile(candidate, output / spec["rom"])
    for name, checksum in expected.items():
        if name != spec["rom"]:
            assert digest(DELIVERY / name) == checksum
            shutil.copyfile(DELIVERY / name, output / name)
    shutil.copyfile(sums, output / sums.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-rom", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    prepare(args.base_rom, args.output)
