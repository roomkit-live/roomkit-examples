"""Exercise the offline catalogue check without running the example."""

import runpy
from pathlib import Path

import pytest

check_imports = runpy.run_path(str(Path(__file__).parents[2] / "scripts/check.py"))["check_imports"]


def test_contracts_and_mocks_stay_in_the_sdk(tmp_path: Path) -> None:
    source = tmp_path / "example.py"
    source.write_text(
        "from roomkit.providers.ai import AIProvider, MockAIProvider\n"
        "from roomkit_providers.llm.openai import OpenAI\n"
        "raise AssertionError('the check must not run the example')\n"
    )
    check_imports(source)


def test_deprecated_sdk_alias_points_to_the_replacement(tmp_path: Path) -> None:
    source = tmp_path / "example.py"
    source.write_text("from roomkit.providers.openai import OpenAIAIProvider as Chat\n")
    with pytest.raises(SystemExit, match="example.py:1: .*from roomkit_providers.llm.openai"):
        check_imports(source)
