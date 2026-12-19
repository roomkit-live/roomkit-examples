"""Run the offline Cargo targets, optionally against a candidate Rust SDK."""

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
import tomllib
from pathlib import Path

RUST = Path(__file__).resolve().parents[1] / "rust"


def run_all(folder: Path, *, candidate: bool = False) -> None:
    cargo = os.environ.get("CARGO", "cargo")
    targets = tomllib.loads((folder / "Cargo.toml").read_text())["example"]
    # A local SDK can need a different dependency graph in its temporary copy.
    command = [cargo, "build", "--examples"]
    if not candidate:
        command.append("--locked")
    subprocess.run(command, cwd=folder, check=True)
    for target in targets:
        name = target["name"]
        if Path(target["path"]).stem != name:
            raise SystemExit(f"Unexpected source path for {name}")
        print(f"== Rust {name}", flush=True)
        subprocess.run(
            [cargo, "run", "--quiet", "--locked", "--example", name],
            cwd=folder,
            check=True,
            timeout=60,
        )


def check_candidate(sdk: Path) -> None:
    # The original lockfile and the SDK workspace both stay untouched.
    sdk = sdk.resolve()
    with tempfile.TemporaryDirectory() as scratch:
        folder = Path(scratch) / "rust"
        shutil.copytree(RUST, folder, symlinks=True, ignore=shutil.ignore_patterns("target"))
        manifest = folder / "Cargo.toml"
        source = manifest.read_text()
        for crate in ("roomkit", "roomkit-ai", "roomkit-acp", "roomkit-mcp", "roomkit-realtime"):
            path = sdk / "crates" / crate
            if not (path / "Cargo.toml").is_file():
                raise SystemExit(f"Missing SDK crate {path}")
            source, count = re.subn(
                rf"^{crate} = \{{ git = .*?\}}$",
                lambda _: f"{crate} = {{ path = {json.dumps(str(path))} }}",
                source,
                flags=re.MULTILINE,
            )
            if count != 1:
                raise SystemExit(f"Expected one Git dependency for {crate}")
        manifest.write_text(source)
        os.environ.setdefault("CARGO_TARGET_DIR", str(sdk / "target" / "catalogue"))
        run_all(folder, candidate=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path)
    args = parser.parse_args()
    if args.sdk:
        check_candidate(args.sdk)
    else:
        run_all(RUST)
