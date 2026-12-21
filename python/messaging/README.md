# Messaging

Connect SMS, RCS, chat applications and other messaging channels. [All Python examples](../README.md)

Run from `roomkit-examples/python/`. Check the source for credentials, devices,
extra software and arguments before running an example.

The SMS webhook demo processes four sample messages offline.
The Twilio and VoiceMeUp demos also run without network access or credentials.
Use `--extra providers` to install the native bindings.

The Messenger demo verifies a signed webhook, skips the read receipt and sends
one reply to a local Graph API simulation. It uses synthetic credentials.

Both Telegram demos can run against a local Bot API simulation. The edit and
delete demo always uses it. Keep `--offline` for the bot demo to ignore all
credentials. Without it, set `TELEGRAM_BOT_TOKEN` to read from a real bot.
Only set `TELEGRAM_WEBHOOK_URL` and `TELEGRAM_WEBHOOK_SECRET` on a test bot.
That mode replaces the current webhook and removes the new webhook on success.

The HTTP demo parses a sample webhook with the native provider and records the reply offline. To post one sample reply, set `HTTP_WEBHOOK_URL` to your public endpoint and pass `--send`. Set `HTTP_WEBHOOK_SECRET` to sign the JSON body.

The RCS demo sends two requests to a server on your own machine using
synthetic credentials. Twilio receives an RCS-only destination and confirms
acceptance. The simulated Telnyx response reports an SMS fallback. The current
Telnyx endpoint cannot enforce RCS-only delivery.

The email examples each send one real message. Set `EMAIL_FROM` to a verified
sender and `EMAIL_TO` to the intended recipient. Set `SENDGRID_API_KEY` for
SendGrid or `ELASTIC_EMAIL_API_KEY` for Elastic Email.

| Source | Scenario | Launch command |
| --- | --- | --- |
| [async_sms_notification](async_sms_notification.py) | Async SMS notification during a voice conversation | `uv run --locked python -m messaging.async_sms_notification` |
| [buzz_agent](buzz_agent.py) | Native Buzz relay with owner shutdown and an inactivity limit | `uv run --locked --extra providers python -m messaging.buzz_agent` |
| [buzz_bot](buzz_bot.py) | Threaded replies and reactions on the native Buzz relay | `uv run --locked --extra providers python -m messaging.buzz_bot` |
| [cancel_delivery](cancel_delivery.py) | Cancel a suspended tool, drain it, and continue using the same RoomKit | `uv run --locked python -m messaging.cancel_delivery` |
| [cancel_delivery_by_key](cancel_delivery_by_key.py) | Cancel one of two tasks running in the same room, by a key of your own | `uv run --locked python -m messaging.cancel_delivery_by_key` |
| [composite_messages](composite_messages.py) | Composite (multi-part) messages | `uv run --locked python -m messaging.composite_messages` |
| [delivery_status_webhook](delivery_status_webhook.py) | Delivery status tracking with webhooks | `uv run --locked python -m messaging.delivery_status_webhook` |
| [discord_bot](discord_bot.py) | Discord bot example — bidirectional messaging via the gateway | `uv run --locked --extra discord python -m messaging.discord_bot` |
| [edit_delete_by_platform_id](edit_delete_by_platform_id.py) | Edit and delete a platform's message by the id the platform gave it | `uv run --locked --extra providers python -m messaging.edit_delete_by_platform_id` |
| [edit_delete_messages](edit_delete_messages.py) | Message editing and deletion | `uv run --locked python -m messaging.edit_delete_messages` |
| [elasticemail](elasticemail.py) | Elastic Email example — send an email through Elastic Email | `uv run --locked --extra providers python -m messaging.elasticemail` |
| [facebook_messenger](facebook_messenger.py) | Verify a Messenger webhook and deliver a reply on loopback | `uv run --locked --extra providers python -m messaging.facebook_messenger` |
| [http_webhook](http_webhook.py) | HTTP webhook example — receive and send messages via generic HTTP | `uv run --locked --extra providers python -m messaging.http_webhook` |
| [location_sharing](location_sharing.py) | Location sharing between channels | `uv run --locked python -m messaging.location_sharing` |
| [message_threading](message_threading.py) | Message threading (flat two-level, Slack/Teams style) | `uv run --locked python -m messaging.message_threading` |
| [multichannel_bridge](multichannel_bridge.py) | Multi-channel bridge — the unified conversation demo | `uv run --locked python -m messaging.multichannel_bridge` |
| [reactions](reactions.py) | Emoji reactions on messages | `uv run --locked python -m messaging.reactions` |
| [read_receipts](read_receipts.py) | Read receipts and delivery tracking | `uv run --locked python -m messaging.read_receipts` |
| [rich_content_buttons](rich_content_buttons.py) | Rich content with buttons, cards, and quick replies | `uv run --locked python -m messaging.rich_content_buttons` |
| [rcs_delivery](rcs_delivery.py) | Compare Twilio RCS-only delivery and Telnyx SMS fallback on loopback | `uv run --locked --extra providers python -m messaging.rcs_delivery` |
| [shared_sms_number](shared_sms_number.py) | One SMS number, many customers: each conversation stays its own | `uv run --locked python -m messaging.shared_sms_number` |
| [sendgrid](sendgrid.py) | Send one real email with SendGrid and check its message ID | `uv run --locked --extra providers python -m messaging.sendgrid` |
| [sms_webhooks](sms_webhooks.py) | Receive the same SMS through Twilio, Telnyx, Sinch and VoiceMeUp offline | `uv run --locked --extra providers python -m messaging.sms_webhooks` |
| [sms_and_agents](sms_and_agents.py) | A colleague on SMS in the same Room as your coding agent | `uv run --locked --extra console python -m messaging.sms_and_agents` |
| [teams_bot](teams_bot.py) | Microsoft Teams bot example — receive and echo messages via Bot Framework | `uv run --locked --extra teams python -m messaging.teams_bot` |
| [teams_echo](teams_echo.py) | Microsoft Teams echo bot — minimal example using MockTeamsProvider | `uv run --locked --extra providers python -m messaging.teams_echo` |
| [telegram_bot](telegram_bot.py) | Telegram Bot example — parse Telegram updates and read the Bot API | `uv run --locked --extra providers python -m messaging.telegram_bot --offline` |
| [twilio_whatsapp](twilio_whatsapp.py) | Twilio WhatsApp example — one Twilio number on SMS and on WhatsApp | `uv run --locked --extra providers python -m messaging.twilio_whatsapp` |
| [typing_indicators](typing_indicators.py) | Typing indicators with the realtime backend | `uv run --locked python -m messaging.typing_indicators` |
| [voicemeup_sms](voicemeup_sms.py) | VoiceMeUp SMS example — parse an inbound VoiceMeUp webhook into a room | `uv run --locked --extra providers python -m messaging.voicemeup_sms` |
| [webhook_signature_verification](webhook_signature_verification.py) | Verifying a webhook signature before trusting its payload | `uv run --locked --extra providers python -m messaging.webhook_signature_verification` |
| [websocket_streaming](websocket_streaming.py) | WebSocket streaming text delivery | `uv run --locked python -m messaging.websocket_streaming` |
| [whatsapp_inbox](whatsapp_inbox.py) | Receive live WhatsApp texts in RoomKit rooms | `uv run --locked --extra whatsapp-personal python -m messaging.whatsapp_inbox --help` |

## RoomKit Providers

| Source | Scenario | Command |
| --- | --- | --- |
| [`whatsapp_personal`](whatsapp/whatsapp_personal.py) | Use a linked WhatsApp test device | `uv run --locked --extra providers python messaging/whatsapp/whatsapp_personal.py --help` |
| [`whatsapp_video_echo`](whatsapp/whatsapp_video_echo.py) | Echo a video call from an approved contact | `uv run --locked --extra providers python messaging/whatsapp/whatsapp_video_echo.py --help` |

### Link a WhatsApp test device

From `python/`, use an empty, private directory. Open **Linked devices** on
the test phone and scan the QR displayed locally. Never share the QR or the
directory. A Neonize SQLite file or PostgreSQL URL cannot be reused. Keep the
old session separate and pair the new device explicitly.

```sh
uv run --locked --extra whatsapp-personal python messaging/whatsapp/whatsapp_personal.py ~/.roomkit/whatsapp --pair
uv run --locked --extra whatsapp-personal python -m messaging.whatsapp_inbox ~/.roomkit/whatsapp
```

The inbox attaches a native source and a channel to RoomKit. A new private
text prints a receipt without the sender or body. Use `--show-text` only on a
private terminal. Stop with Ctrl+C before using the same device in another
program. To test sending, run `whatsapp_personal.py` with the same directory
and `--self-chat`. It asks for confirmation before sending.
