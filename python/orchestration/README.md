# Orchestration

Coordinate specialists, handoffs and external agents. [All Python examples](../README.md)

Run from `roomkit-examples/python/`. Check the source for credentials, devices,
extra software and arguments before running an example.

| Source | Scenario | Launch command |
| --- | --- | --- |
| [acp_claude_code](acp_claude_code.py) | Interactive Claude Code session through RoomKit's ACP channel | `uv run --locked --extra acp --extra console python -m orchestration.acp_claude_code` |
| [acp_multi_agent](acp_multi_agent.py) | Two coding agents in one Room — Claude Code and Codex, one console | `uv run --locked --extra acp --extra console python -m orchestration.acp_multi_agent` |
| [acp_room_mcp](acp_room_mcp.py) | Claude Code with an MCP server per room, every session opened in one mode, over ACP | `uv run --locked --extra acp --extra mcp python -m orchestration.acp_room_mcp` |
| [acp_session_recovery](acp_session_recovery.py) | Recover a refused ACP prompt once, using a local demonstration transport | `uv run --locked --extra acp python -m orchestration.acp_session_recovery` |
| [background_agent_task](background_agent_task.py) | Background agent delegation via kit.delegate() | `uv run --locked python -m orchestration.background_agent_task` |
| [cancel_background_task](cancel_background_task.py) | An agent cancels a background task the person no longer wants | `uv run --locked python -m orchestration.cancel_background_task` |
| [declared_supervisor](declared_supervisor.py) | A supervisor and its worker the kit holds by their declarations alone | `uv run --locked python -m orchestration.declared_supervisor` |
| [delegate_task_context](delegate_task_context.py) | An agent delegates with what the worker needs: its context and the conversation | `uv run --locked python -m orchestration.delegate_task_context` |
| [discussion_acp](discussion_acp.py) | Claude Code takes part in a discussion, over ACP (RFC §6.4, §19.7.5) | `uv run --locked --extra acp --extra console python -m orchestration.discussion_acp` |
| [discussion_background](discussion_background.py) | Talking and working: long work runs as a task, off the floor (RFC §19.7.5 rule 19) | `uv run --locked python -m orchestration.discussion_background` |
| [discussion_console](discussion_console.py) | Talk with a team of agents from a full-screen terminal: Discussion + DiscussionConsole | `uv run --locked --extra console --extra providers python -m orchestration.discussion_console` |
| [discussion_dispatch](discussion_dispatch.py) | Who takes a message that names nobody: a discussion's dispatch policy (RFC §19.7.5 rule 18) | `uv run --locked --extra typesafe python -m orchestration.discussion_dispatch` |
| [discussion_group_chat](discussion_group_chat.py) | A group chat of agents and a person: the Discussion strategy | `uv run --locked python -m orchestration.discussion_group_chat` |
| [discussion_two_workers](discussion_two_workers.py) | One discussion served by two worker processes (RFC §19.7.5 rule 16) | `uv run --locked python -m orchestration.discussion_two_workers` |
| [orchestration_approval_loop](orchestration_approval_loop.py) | Loop orchestration strategy example | `uv run --locked python -m orchestration.orchestration_approval_loop` |
| [orchestration_loop](orchestration_loop.py) | Pipeline with a coder/reviewer return trip (can_return_to) | `uv run --locked python -m orchestration.orchestration_loop` |
| [orchestration_loop_cli](orchestration_loop_cli.py) | Interactive loop orchestration with multiple reviewers | `uv run --locked --extra providers python -m orchestration.orchestration_loop_cli` |
| [orchestration_pipeline](orchestration_pipeline.py) | Multi-agent orchestration pipeline example | `uv run --locked python -m orchestration.orchestration_pipeline` |
| [orchestration_pipeline_cli](orchestration_pipeline_cli.py) | Interactive pipeline triage with CLI | `uv run --locked --extra providers python -m orchestration.orchestration_pipeline_cli` |
| [orchestration_realtime_triage](orchestration_realtime_triage.py) | Speech-to-speech orchestration: SIP call with Gemini Live multi-agent handoff | `uv run --locked --extra sip --extra realtime-gemini python -m orchestration.orchestration_realtime_triage` |
| [orchestration_routing](orchestration_routing.py) | Rule-based routing with ConversationRouter | `uv run --locked python -m orchestration.orchestration_routing` |
| [orchestration_supervisor](orchestration_supervisor.py) | Supervisor orchestration — manual delegation mode | `uv run --locked python -m orchestration.orchestration_supervisor` |
| [orchestration_supervisor_parallel_tasks](orchestration_supervisor_parallel_tasks.py) | Parallel analysis workflow | `uv run --locked --extra providers python -m orchestration.orchestration_supervisor_parallel_tasks` |
| [orchestration_supervisor_sequential_content_workflow](orchestration_supervisor_sequential_content_workflow.py) | Sequential content creation workflow | `uv run --locked --extra providers python -m orchestration.orchestration_supervisor_sequential_content_workflow` |
| [orchestration_supervisor_voice_parallel](orchestration_supervisor_voice_parallel.py) | Voice parallel analysis workflow with Grok Realtime | `uv run --locked --extra local-audio --extra webrtc-aec --extra websocket --extra providers python -m orchestration.orchestration_supervisor_voice_parallel` |
| [orchestration_swarm](orchestration_swarm.py) | Swarm orchestration strategy example | `uv run --locked python -m orchestration.orchestration_swarm` |
| [orchestration_swarm_cli](orchestration_swarm_cli.py) | Interactive swarm orchestration with specialist agents | `uv run --locked --extra providers python -m orchestration.orchestration_swarm_cli` |
| [orchestration_voice_mediator](orchestration_voice_mediator.py) | Channel-aware content adaptation with visibility routing | `uv run --locked python -m orchestration.orchestration_voice_mediator` |
| [orchestration_voice_triage](orchestration_voice_triage.py) | Voice orchestration: SIP call with multi-agent pipeline + background delegation | `uv run --locked --extra sip --extra gemini --extra deepgram --extra elevenlabs --extra sherpa-onnx python -m orchestration.orchestration_voice_triage` |
| [strategy_on_the_fly](strategy_on_the_fly.py) | Change a room's orchestration while it lives: install_strategy / uninstall_strategy | `uv run --locked python -m orchestration.strategy_on_the_fly` |
| [task_end_reason](task_end_reason.py) | A task that did not complete tells its requester why | `uv run --locked python -m orchestration.task_end_reason` |
| [task_progress_note](task_progress_note.py) | An agent that knows how far its background task got, without a tool call | `uv run --locked python -m orchestration.task_progress_note` |

## RoomKit Tools

| Source | Scenario | Command |
| --- | --- | --- |
| [`roomkit_agents`](tools/roomkit_agents.py) | Resolve agents from static definitions or at runtime | `uv run --locked --extra tools --extra vllm python -m orchestration.tools.roomkit_agents` |
| [`roomkit_automations`](tools/roomkit_automations.py) | Schedule a briefing using fixture data | `uv run --locked --extra tools --extra vllm python -m orchestration.tools.roomkit_automations` |
| [`roomkit_background`](tools/roomkit_background.py) | Keep a conversation going during a code review | `uv run --locked --extra tools --extra vllm python -m orchestration.tools.roomkit_background` |
| [`roomkit_delegate`](tools/roomkit_delegate.py) | Pass a read request to another agent and return its report | `uv run --locked --extra tools --extra vllm python -m orchestration.tools.roomkit_delegate` |
| [`roomkit_event_sources`](tools/roomkit_event_sources.py) | Deliver native events to a RoomKit conversation | `uv run --locked --extra tools --extra vllm python -m orchestration.tools.roomkit_event_sources` |
| [`roomkit_plans`](tools/roomkit_plans.py) | Create and update a plan during a conversation | `uv run --locked --extra tools --extra vllm python -m orchestration.tools.roomkit_plans` |
