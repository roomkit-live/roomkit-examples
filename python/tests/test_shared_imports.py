import subprocess
import sys
from pathlib import Path


def test_the_examples_helpers_import_without_httpx() -> None:
    """Every example starts with ``from shared import ...``; one run in an
    environment holding ``roomkit[openai]`` alone has no httpx."""
    code = "import sys; sys.modules['httpx'] = None; import shared; print(shared.setup_logging)"
    proc = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
        cwd=Path(__file__).parents[1],
    )
    assert proc.returncode == 0, proc.stderr[-1200:]
