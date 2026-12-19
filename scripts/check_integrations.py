"""Build the Tools or Providers package and run its scripted scenarios only."""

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
# New programs, live model requests and device access always require explicit review.
OFFLINE = {
    "tools": """
        discover_files documentation edit_orders fetch_page job_ends outline_code
        patch_hours plan_progress process_session read_file read_output read_pdf
        search_web shell_background shell_command view_image
    """.split(),
    "providers": """
        agent_fallback agent_skills agent_tool_history agent_tool_search agent_tools
        ai_response_schema anthropic_agent behind_a_proxy close_from_a_tool decisions
        gpt_live local_messages local_server managed_gguf mcp_tools one_trace
        openai_agent room_on_sqlite server_agent streamed_answer tool_call_intent
        tts_elevenlabs_speaker web_chat
    """.split(),
}
MEDIA = ["webcam", "room_media_recorder", "livekit_conference"]
CHECK_ONLY = {"tts_elevenlabs_speaker", "webcam", "room_media_recorder"}


def match_provider_core(source: str, sdk: Path) -> str:
    """Use one RoomKit type identity for provider crates and their examples."""
    workspace = tomllib.loads((sdk / "Cargo.toml").read_text())["workspace"]
    core = workspace["dependencies"]["roomkit"]
    # Include direct SDK dependencies such as roomkit-mcp even when the
    # provider workspace does not itself depend on that particular crate.
    git = json.dumps(core["git"])
    pin = f"version = {json.dumps(core['version'])}, git = {git}, rev = {json.dumps(core['rev'])}"
    pattern = (
        rf'^(roomkit(?:-[\w-]+)? = {{ )version = "[^"]+", git = {re.escape(git)}, rev = "[a-f0-9]+"'
    )
    updated = re.sub(pattern, lambda match: match[1] + pin, source, flags=re.MULTILINE)
    manifest = tomllib.loads(updated)
    for section in ("dependencies", "dev-dependencies"):
        for crate, dep in manifest.get(section, {}).items():
            if (
                isinstance(dep, dict)
                and dep.get("git") == core["git"]
                and dep.get("rev") != core["rev"]
            ):
                raise SystemExit(f"Could not align {crate} with the provider checkout")
    return updated


def use_checkout(folder: Path, package: str, sdk: Path) -> None:
    """Resolve only the selected project's crates from a sibling or CI checkout."""
    # Match the candidate's tested versions for shared dependencies. Cargo
    # adds example-only packages to this temporary lock during the build.
    shutil.copyfile(sdk / "Cargo.lock", folder / "Cargo.lock")
    manifest = folder / "Cargo.toml"
    source = manifest.read_text()
    if package == "providers":
        source = match_provider_core(source, sdk)
    crate_count = 0

    def replace(match: re.Match[str]) -> str:
        nonlocal crate_count
        crate = match[1]
        if crate == "roomkit-tools-roomkit":
            path = sdk / "adapters" / "roomkit"
        else:
            path = sdk / "crates" / crate
        if not (path / "Cargo.toml").is_file():
            raise SystemExit(f"Missing crate {path}")
        crate_count += 1
        return f"{crate} = {{ path = {json.dumps(str(path))}"

    pattern = rf'^(roomkit-{package}-[\w-]+) = {{ git = "[^"]+", rev = "[a-f0-9]+"'
    manifest.write_text(re.sub(pattern, replace, source, flags=re.MULTILINE))
    if not crate_count:
        raise SystemExit(f"No {package} dependencies in {manifest}")


def run(folder: Path, args: argparse.Namespace) -> None:
    cargo = os.environ.get("CARGO", "cargo")
    names = list(OFFLINE[args.package])
    prefix = []
    if args.package == "providers" and args.sdk:
        prefix = [str(args.sdk / "scripts/no-network.sh")]
    if args.media:
        names.extend(MEDIA)
    if args.database:
        names = [args.database]
        prefix = []  # Only the explicitly requested integration uses a test server.
    targets = tomllib.loads((folder / "Cargo.toml").read_text())["example"]
    features = sorted(
        {f for t in targets if t["name"] in names for f in t.get("required-features", [])}
    )
    flags = ["--features", ",".join(features)] if features else []
    selection = ["--example", names[0]] if args.database else ["--examples"]
    # A candidate checkout may have changed its dependency graph. Only its scratch
    # copy can update the lock. Execution always uses that exact graph offline.
    build = [cargo, "build", *selection, *flags]
    if not args.sdk:
        build.append("--locked")
    subprocess.run(build, cwd=folder, check=True)
    for name in names:
        print(f"== {args.package} {name}", flush=True)
        command = [
            *prefix,
            cargo,
            "run",
            "--quiet",
            "--offline",
            "--locked",
            *flags,
            "--example",
            name,
        ]
        if name in CHECK_ONLY:
            command.extend(["--", "--check"])
        subprocess.run(command, cwd=folder, check=True, timeout=120)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", choices=OFFLINE)
    parser.add_argument("--sdk", type=Path)
    tasks = parser.add_mutually_exclusive_group()
    tasks.add_argument("--media", action="store_true")
    tasks.add_argument("--database", choices=["two_processes", "room_on_postgres"])
    args = parser.parse_args()
    if (args.media or args.database) and args.package != "providers":
        parser.error("Media and database checks require the providers package.")
    source = RUST / args.package
    if not args.sdk:
        run(source, args)
        return
    args.sdk = args.sdk.resolve()
    os.environ.setdefault("CARGO_TARGET_DIR", str(args.sdk / "target" / "catalogue"))
    with tempfile.TemporaryDirectory() as scratch:
        folder = Path(scratch) / args.package
        shutil.copytree(source, folder, symlinks=True, ignore=shutil.ignore_patterns("target"))
        use_checkout(folder, args.package, args.sdk)
        run(folder, args)


if __name__ == "__main__":
    main()
