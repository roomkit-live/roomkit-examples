"""Check the catalogue and run only scenarios approved for unattended use."""

import ast
import importlib
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON = ROOT / "python"
RUST = ROOT / "rust"
OFFLINE = (
    "rooms/room_lifecycle",
    "rooms/hook_moderation",
    "agents/agent_steered_turn",
    "desktop/desktop_observations",
)


def check_catalogue() -> None:
    for doc in [*ROOT.glob("*.md"), *ROOT.glob("*/README.md")]:
        for link in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
            if "://" not in link and not (doc.parent / link.split("#")[0]).exists():
                raise SystemExit(f"{doc}: missing {link}")

    index = (ROOT / "README.md").read_text()
    manifest = tomllib.loads((RUST / "Cargo.toml").read_text())
    targets = {e["name"]: e["path"] for e in manifest["example"]}
    for scenario in OFFLINE:
        if targets.get(Path(scenario).name) != f"{scenario}.rs":
            raise SystemExit(f"Missing Cargo target for {scenario}")
        for path in [f"python/{scenario}.py", f"rust/{scenario}.rs"]:
            if f"]({path})" not in index:
                raise SystemExit(f"Missing README link to {path}")


def check_imports(path: Path) -> None:
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "roomkit":
            module = importlib.import_module(node.module)
            for item in node.names:
                if item.name not in getattr(module, "__all__", ()):
                    raise SystemExit(f"{path}:{node.lineno}: {node.module}.{item.name} is private")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    check_catalogue()
    for helper in (PYTHON / "shared").glob("*.py"):
        check_imports(helper)
    for scenario in OFFLINE:
        check_imports(PYTHON / f"{scenario}.py")
        print(f"== Python {scenario}", flush=True)
        subprocess.run(
            [sys.executable, "-m", scenario.replace("/", ".")], cwd=PYTHON, check=True, timeout=30
        )
    subprocess.run(["cargo", "build", "--locked", "--examples"], cwd=RUST, check=True)
    for scenario in OFFLINE:
        print(f"== Rust {scenario}", flush=True)
        subprocess.run(
            ["cargo", "run", "--locked", "--example", Path(scenario).name],
            cwd=RUST,
            check=True,
            timeout=30,
        )
