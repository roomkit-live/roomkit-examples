"""Check the catalogue and run only scenarios approved for unattended use."""

import ast
import importlib
import re
import subprocess
import sys
import tomllib
import warnings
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
    for doc in [*ROOT.glob("*.md"), *ROOT.glob("*/README.md"), *ROOT.glob("*/*/README.md")]:
        for link in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
            if "://" not in link and not (doc.parent / link.split("#")[0]).exists():
                raise SystemExit(f"{doc}: missing {link}")

    index = (ROOT / "README.md").read_text()
    manifest = tomllib.loads((RUST / "Cargo.toml").read_text())
    targets = {e["name"]: e["path"] for e in manifest["example"]}
    for name, path in targets.items():
        topic = RUST / Path(path).parts[0]
        link = f"]({(RUST / path).relative_to(topic)})"
        lines = [line for line in (topic / "README.md").read_text().splitlines() if link in line]
        if len(lines) != 1 or f"--example {name}`" not in lines[0]:
            raise SystemExit(f"Missing or invalid Rust catalogue entry for {name}")
    for package in ("tools", "providers"):
        folder = RUST / package
        table = (folder / "README.md").read_text().splitlines()
        for target in tomllib.loads((folder / "Cargo.toml").read_text())["example"]:
            name = target["name"]
            path = target["path"]
            lines = [line for line in table if f"]({path})" in line]
            flags = target.get("required-features", [])
            if (
                not (folder / path).is_file()
                or len(lines) != 1
                or f"--example {name}" not in lines[0]
                or (flags and f"--features {','.join(flags)} " not in lines[0])
            ):
                raise SystemExit(f"Check catalogue command for {package}/{path}")
    for scenario in OFFLINE:
        if targets.get(Path(scenario).name) != f"{scenario}.rs":
            raise SystemExit(f"Missing Cargo target for {scenario}")
        for path in [f"python/{scenario}.py", f"rust/{scenario}.rs"]:
            if f"]({path})" not in index:
                raise SystemExit(f"Missing README link to {path}")


def check_imports(path: Path) -> None:
    tree = ast.parse(path.read_text(), filename=str(path))
    doc = ast.get_docstring(tree) or ""
    for line in re.sub(r"\\\n[ \t]+", " ", doc).splitlines():
        if line.count("uv run ") > 1:
            raise SystemExit(f"{path}: nested uv run command")
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "roomkit":
            check_sdk_names(path, node)


def check_sdk_names(path: Path, node: ast.ImportFrom) -> None:
    # Migrated names stay in __all__ until the compatibility period ends.
    # Resolve SDK exports without executing the example.
    assert node.module
    with warnings.catch_warnings():
        warnings.filterwarnings("error", r"roomkit[.].* is deprecated", FutureWarning)
        try:
            module = importlib.import_module(node.module)
            for item in node.names:
                if item.name not in getattr(module, "__all__", ()):
                    raise SystemExit(f"{path}:{node.lineno}: {node.module}.{item.name} is private")
                getattr(module, item.name)
        except (FutureWarning, ImportError, AttributeError) as exc:
            raise SystemExit(f"{path}:{node.lineno}: {exc}") from exc


def check_python() -> None:
    # Reading syntax and SDK exports leaves live examples and device drivers idle.
    extras = tomllib.loads((PYTHON / "pyproject.toml").read_text())["project"][
        "optional-dependencies"
    ]
    count = 0
    for topic in PYTHON.iterdir():
        if not topic.is_dir() or topic.name.startswith((".", "_")) or topic.name == "tests":
            continue
        for source in topic.rglob("*.py"):
            check_imports(source)
        if topic.name == "shared":
            continue
        catalogue = (topic / "README.md").read_text()
        for flag in re.findall(r"--extra ([\w-]+)", catalogue):
            if flag not in extras:
                raise SystemExit(f"{topic}: unknown extra {flag}")
        for source in topic.rglob("*.py"):
            if source.name == "__init__.py" or "mcp_servers" in source.parts:
                continue
            if source.parent.name == "screen_assistant" and source.name != "__main__.py":
                continue
            if source.parent.name == "native" and source.name.startswith("native_"):
                continue
            module = source.relative_to(PYTHON).with_suffix("")
            if source.name == "__main__.py":
                module = module.parent
            entry = f"]({source.relative_to(topic)})"
            lines = [line for line in catalogue.splitlines() if entry in line]
            name = ".".join(module.parts)
            if len(lines) != 1 or not any(
                cmd in lines[0]
                for cmd in (
                    f"python -m {name}`",
                    f"python -m {name} ",
                    f"uvicorn {name}:app`",
                    f"python {source.relative_to(PYTHON)}`",
                    f"python {source.relative_to(PYTHON)} ",
                )
            ):
                raise SystemExit(f"Missing or invalid catalogue entry for {source}")
            count += 1
    print(f"Checked {count} Python programs", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    check_catalogue()
    check_python()
    for scenario in OFFLINE:
        print(f"== Python {scenario}", flush=True)
        subprocess.run(
            [sys.executable, "-m", scenario.replace("/", ".")], cwd=PYTHON, check=True, timeout=30
        )
