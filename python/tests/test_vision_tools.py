"""Check the actual tool wiring without activating a camera or desktop session."""

from unittest.mock import MagicMock, patch

import pytest
from roomkit.video import MockVisionProvider

pytest.importorskip("roomkit_providers")
pytest.importorskip("roomkit_tools")


async def test_descriptions_follow_the_selected_monitor() -> None:
    pytest.importorskip("mss")
    from desktop.screen_assistant.state import ScreenAssistantState
    from roomkit_tools.roomkit.vision import DescribeScreenTool, ScreenInputTools

    state = ScreenAssistantState(MockVisionProvider(["First", "Second"]), MagicMock(), MagicMock())
    assert isinstance(state.screen_tool, DescribeScreenTool)
    assert isinstance(state.input_tools, ScreenInputTools)
    mss = MagicMock()
    desktop = mss.mss.return_value.__enter__.return_value
    primary = {"left": 0, "top": 0, "width": 64, "height": 48}
    second = dict(primary, left=64)
    desktop.monitors = [{}, primary, second]
    desktop.grab.return_value = MagicMock(width=64, height=48, rgb=bytes(64 * 48 * 3))
    with patch.dict("sys.modules", {"mss": mss}):
        assert await state.screen_tool.analyze("What is visible?") == "First"
        desktop.grab.assert_called_once_with(primary)
        state.switch_monitor(2)
        assert await state.screen_tool.analyze("And here?") == "Second"
        desktop.grab.assert_called_with(second)


def test_webcam_uses_the_description_adapters() -> None:
    from media.video import webcam_assistant
    from roomkit_tools.roomkit.vision import DescribeWebcamTool, ListWebcamsTool

    assert webcam_assistant.DescribeWebcamTool is DescribeWebcamTool
    assert webcam_assistant.ListWebcamsTool is ListWebcamsTool
