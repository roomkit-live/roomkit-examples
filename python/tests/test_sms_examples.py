"""Exercise the SMS examples offline with the installed native providers."""

from __future__ import annotations

from importlib.util import find_spec

import pytest

pytestmark = pytest.mark.skipif(
    find_spec("roomkit_providers") is None, reason="requires --extra providers"
)


async def test_four_vendors_reach_their_rooms(capsys: pytest.CaptureFixture[str]) -> None:
    from messaging import sms_webhooks as demo

    await demo.main()
    assert capsys.readouterr().out.splitlines() == [
        f"{vendor}: {demo.SENDER} -> {demo.RECIPIENT} | {demo.TEXT}"
        for vendor in ("twilio", "telnyx", "sinch", "voicemeup")
    ]


async def test_voicemeup_inbound_history(capsys: pytest.CaptureFixture[str]) -> None:
    from messaging import voicemeup_sms

    await voicemeup_sms.main()
    output = capsys.readouterr().out
    assert "Processed: blocked=False" in output
    assert "[sms-main] Hello from the outside!" in output


async def test_twilio_routes_sms_and_whatsapp_separately(caplog: pytest.LogCaptureFixture) -> None:
    from messaging import twilio_whatsapp as demo

    caplog.set_level("INFO", logger=demo.logger.name)
    await demo.main()
    lines = [r.getMessage() for r in caplog.records if r.name == demo.logger.name]
    assert [line.split()[0] for line in lines] == ["sms", "whatsapp"]
    assert all(line.endswith(f"replies to {demo.CUSTOMER}") for line in lines)
    assert len({line.split("room ")[1].split(",")[0] for line in lines}) == 2


async def test_twilio_only_accepts_the_original_request(capsys: pytest.CaptureFixture[str]) -> None:
    from messaging import webhook_signature_verification as demo

    await demo.main()
    output = capsys.readouterr().out
    assert output.count("verified: True") == 1
    assert output.count("verified: False") == 3
