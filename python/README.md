# Python examples

Run commands from `roomkit-examples/python/` with Python 3.12+ and
[uv](https://docs.astral.sh/uv/). The lockfile selects [RoomKit aff673b1](https://github.com/roomkit-live/roomkit/commit/aff673b1562fbd428e770c8881c670bb5885908c).
Start with one of these local examples. They require no credentials or devices.

```sh
uv run --locked python -m rooms.room_lifecycle
uv run --locked python -m rooms.hook_moderation
uv run --locked python -m agents.agent_steered_turn
uv run --locked python -m desktop.desktop_observations
```

## Find an example

Open the source for environment variables, required services, assets and
command-line options. Some examples use paid services, local devices or a
real desktop. Run only the commands for the features you want to try.

| Topic | Programs | What you can try |
| --- | ---: | --- |
| [Rooms and hooks](rooms/README.md) | 20 | Create rooms, moderate messages and manage membership. |
| [Messaging](messaging/README.md) | 35 | Connect SMS, chat applications and other messaging channels. |
| [Agents](agents/README.md) | 26 | Build agents, steer turns and manage memory. |
| [Orchestration](orchestration/README.md) | 38 | Coordinate specialists, handoffs and external agents. |
| [Models](models/README.md) | 28 | Choose a provider and configure model requests. |
| [Tools and skills](tools/README.md) | 45 | Run tools, serve MCP requests and expose skills. |
| [Voice](voice/README.md) | 66 | Transcribe, synthesize and process audio. |
| [Realtime voice](realtime/README.md) | 36 | Connect a live speech model to a voice channel. |
| [Telephony](telephony/README.md) | 24 | Handle SIP calls and RTP media. |
| [Conferencing](conferencing/README.md) | 16 | Manage meetings, participants and conference media. |
| [Media](media/README.md) | 14 | Work with video, images and recordings. |
| [Desktop](desktop/README.md) | 11 | Observe an interface or connect a screen assistant. |
| [Infrastructure](infrastructure/README.md) | 22 | Configure storage, telemetry and turn execution. |

## Tools and Providers

The `providers` extra installs [RoomKit Providers 0.32.0](https://pypi.org/project/roomkit-providers/0.32.0/)
from PyPI. Wheels are available for CPython 3.12+ on Linux x86-64 and ARM64
(glibc 2.34+), and macOS 26+ on Apple Silicon. For other targets, check the
[build requirements](https://github.com/roomkit-live/roomkit-providers/blob/v0.32.0/CONTRIBUTING.md#development-environment)
before installing from source. To read the catalogue offline, unset
`OPENAI_API_KEY` and `OPENROUTER_API_KEY` first.

```sh
uv run --locked --extra providers python -m models.list_models
```

The `tools` extra installs [RoomKit Tools 0.9.0](https://pypi.org/project/roomkit-tools/0.9.0/)
from PyPI, including the screen and webcam description tools. CPython 3.12+
can use prebuilt wheels on Linux x86-64 (glibc 2.34+), macOS on Apple Silicon
and Windows x86-64. For other platforms, see the
[Tools installation guide](https://github.com/roomkit-live/roomkit-tools/blob/v0.9.0/guide/installation.md).

- [Read a file with Tools](tools/README.md#roomkit-tools)
- [Stream Amazon Ergo via Bedrock or Vercel](models/README.md#amazon-ergo)
- [Talk to Amazon Nova Sonic](realtime/README.md#amazon-nova-sonic)
- [Choose an AI provider](agents/README.md#roomkit-providers)
- [Monitor both sides of a call](realtime/README.md#monitor-both-sides-of-a-call)
- [Connect a voice model](realtime/README.md#roomkit-providers)
- [Choose a ZONOS3 voice and save a WAV](voice/README.md#zonos3-mini)
- [Run a desktop example](desktop/README.md#roomkit-tools)

## Install only what you need

The base environment includes the SDK and its core dependencies. The topic
tables add the relevant extras for each example. Follow the source file for
any additional setup. For example, run a scripted customer and a local MCP
server with the following command.

```sh
uv run --locked --extra mcp python -m tools.mcp.mcp_question_handler
```

Use separate runs for incompatible speech libraries. Some local voice
providers require Python 3.12. Use `uv run --python 3.12` for those examples.

Running a module with `-m` makes [shared](shared/) importable from each
topic. The room, channels, hooks and tools stay in the example.
The four ASGI applications use Uvicorn. Their topic pages show the exact commands.

Run `uv run --locked --group test python -m pytest -q` for the local tests.
[Compare the SDKs](../README.md) or [find an old path](../MIGRATION.md).
