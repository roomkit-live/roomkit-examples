"""Verify the native RCS requests and the simulated vendor responses."""

from __future__ import annotations

from importlib.util import find_spec

import pytest

pytestmark = pytest.mark.skipif(
    find_spec("roomkit_providers") is None, reason="requires --extra providers"
)


async def test_rcs_only_and_sms_fallback(capsys: pytest.CaptureFixture[str]) -> None:
    from messaging import rcs_delivery as demo

    await demo.main()
    assert capsys.readouterr().out.splitlines() == [
        f"Twilio recipient: rcs:{demo.RECIPIENT} | {demo.TEXT}",
        "Twilio accepted: SM1",
        f"Telnyx recipient: {demo.RECIPIENT} | {demo.TEXT}",
        "Telnyx result: sms | fallback=True",
    ]
