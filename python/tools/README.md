# Tools and skills

Run tools, serve MCP requests and expose skills. [All Python examples](../README.md)

Run from `roomkit-examples/python/`. Check the source for credentials, devices,
extra software and arguments before running an example.

## Agent tools

| Source | Scenario | Launch command |
| --- | --- | --- |
| [ai_human_input](agent_tools/ai_human_input.py) | Human-in-the-loop tool calls with HumanInputToolHandler | `uv run --locked python -m tools.agent_tools.ai_human_input` |
| [ai_tool_history](agent_tools/ai_tool_history.py) | An AI channel's earlier tool calls, read back on the next turn | `uv run --locked python -m tools.agent_tools.ai_tool_history` |
| [ai_tool_search](agent_tools/ai_tool_search.py) | Tool Search — progressive tool disclosure for large tool catalogues | `uv run --locked python -m tools.agent_tools.ai_tool_search` |
| [ai_tools_function_calling](agent_tools/ai_tools_function_calling.py) | AI tools and function calling with per-room config | `uv run --locked python -m tools.agent_tools.ai_tools_function_calling` |
| [external_tool_handler](agent_tools/external_tool_handler.py) | Tool policy and hooks in front of tools an external agent runs | `uv run --locked python -m tools.agent_tools.external_tool_handler` |
| [llamacpp_tools](agent_tools/llamacpp_tools.py) | A local model with tools, and nothing to install or start beside it | `uv run --locked --extra llamacpp python -m tools.agent_tools.llamacpp_tools` |
| [streaming_tools](agent_tools/streaming_tools.py) | Streaming text delivery with tool calls | `uv run --locked python -m tools.agent_tools.streaming_tools` |
| [tool_call_audit](agent_tools/tool_call_audit.py) | Tool call audit — every call, the refused ones included | `uv run --locked python -m tools.agent_tools.tool_call_audit` |
| [tool_call_context](agent_tools/tool_call_context.py) | Per-call tool context — which room, and whose turn | `uv run --locked python -m tools.agent_tools.tool_call_context` |
| [tool_call_events](agent_tools/tool_call_events.py) | Tool call ephemeral events | `uv run --locked python -m tools.agent_tools.tool_call_events` |
| [tool_call_intent](agent_tools/tool_call_intent.py) | A tool call's intent: the sentence a model writes with a call, for the person | `uv run --locked python -m tools.agent_tools.tool_call_intent` |
| [turn_tool_handler](agent_tools/turn_tool_handler.py) | Two rooms share a channel. each turn's host tools use its own backend | `uv run --locked python -m tools.agent_tools.turn_tool_handler` |

## Execution

| Source | Scenario | Launch command |
| --- | --- | --- |
| [sandbox_docker](execution/sandbox_docker.py) | Sandbox with Docker — real container-based code execution | `uv run --locked --extra providers --with "roomkit-sandbox[docker]" python -m tools.execution.sandbox_docker` |
| [sandbox_executor](execution/sandbox_executor.py) | Sandbox Executor — plug a command executor into an AIChannel | `uv run --locked --extra providers python -m tools.execution.sandbox_executor` |
| [sandbox_smolbsd](execution/sandbox_smolbsd.py) | Sandbox with SmolBSD — VM-isolated code execution for local assistants | `uv run --locked --extra providers --with "roomkit-sandbox>=0.5.0" python -m tools.execution.sandbox_smolbsd` |

## MCP

| Source | Scenario | Launch command |
| --- | --- | --- |
| [mcp_apps_host](mcp/mcp_apps_host.py) | Host an MCP App: the model's tools, the view, and the view's own calls | `uv run --locked --extra mcp python -m tools.mcp.mcp_apps_host` |
| [mcp_question_handler](mcp/mcp_question_handler.py) | Answer what an MCP server asks before it runs a tool | `uv run --locked --extra mcp python -m tools.mcp.mcp_question_handler` |
| [mcp_read_resource](mcp/mcp_read_resource.py) | Read an MCP server's resource without listing its tools | `uv run --locked --extra mcp python -m tools.mcp.mcp_read_resource` |
| [mcp_server_labels](mcp/mcp_server_labels.py) | A tool policy that names one MCP server, with two servers composed | `uv run --locked --extra mcp python -m tools.mcp.mcp_server_labels` |
| [mcp_skill_by_uri](mcp/mcp_skill_by_uri.py) | Activate a skill an MCP server points to by its URI, listed or not | `uv run --locked --extra mcp python -m tools.mcp.mcp_skill_by_uri` |
| [mcp_skills](mcp/mcp_skills.py) | The skills an MCP server publishes (MCP Skills extension) | `uv run --locked --extra mcp python -m tools.mcp.mcp_skills` |
| [mcp_stdio_tools](mcp/mcp_stdio_tools.py) | MCP tools from a server started as a command (stdio), with a local model | `uv run --locked --extra llamacpp --extra mcp python -m tools.mcp.mcp_stdio_tools` |
| [mcp_tasks](mcp/mcp_tasks.py) | A tool call an MCP server runs as a task | `uv run --locked --extra mcp python -m tools.mcp.mcp_tasks` |
| [mcp_tool_provider](mcp/mcp_tool_provider.py) | Compose_tool_handlers — local tools and an MCP server's tools behind one handler | `uv run --locked python -m tools.mcp.mcp_tool_provider` |
| [mcp_tool_source](mcp/mcp_tool_source.py) | An MCP server's new tools offered from the next turn on | `uv run --locked --extra mcp python -m tools.mcp.mcp_tool_source` |

## Skills

| Source | Scenario | Launch command |
| --- | --- | --- |
| [agent_skills](skills/agent_skills.py) | Agent Skills — give AI channels specialized knowledge packages | `uv run --locked --extra providers python -m tools.skills.agent_skills` |
| [agent_skills_in_memory](skills/agent_skills_in_memory.py) | Skills from a store, a narrowed copy per agent, and the turn's measured footprint | `uv run --locked python -m tools.skills.agent_skills_in_memory` |
| [skill_active_manifest](skills/skill_active_manifest.py) | A host manifest that knows what the room already loaded | `uv run --locked python -m tools.skills.skill_active_manifest` |
| [skill_visibility](skills/skill_visibility.py) | Skill visibility — advertise less than you can activate | `uv run --locked --extra providers python -m tools.skills.skill_visibility` |

## RoomKit Tools

| Source | Scenario | Command |
| --- | --- | --- |
| [`discover_files`](files/discover_files.py) | List, search and read temporary files | `uv run --locked --extra tools python -m tools.files.discover_files` |
| [`edit_file`](files/edit_file.py) | Create and edit a file in a temporary directory | `uv run --locked --extra tools python -m tools.files.edit_file` |
| [`patch_files`](files/patch_files.py) | Preview and apply a batch of edits | `uv run --locked --extra tools python -m tools.files.patch_files` |
| [`roomkit_code`](files/roomkit_code.py) | Find and repair a bug with five file tools | `uv run --locked --extra tools --extra vllm python -m tools.files.roomkit_code` |
| [`roomkit_docs`](files/roomkit_docs.py) | Search a small collection of local documentation | `uv run --locked --extra tools --extra vllm python -m tools.files.roomkit_docs` |
| [`roomkit_image`](vision/roomkit_image.py) | Send image pixels to a vision model | `uv run --locked --extra tools --extra vllm python -m tools.vision.roomkit_image` |
| [`roomkit_job_ends`](processes/roomkit_job_ends.py) | Notify an agent when a background process finishes | `uv run --locked --extra tools --extra vllm python -m tools.processes.roomkit_job_ends` |
| [`roomkit_ocr`](vision/roomkit_ocr.py) | Read a local image using RustO or a local OCR server | `uv run --locked --extra tools --extra vllm python -m tools.vision.roomkit_ocr --help` |
| [`roomkit_outline`](files/roomkit_outline.py) | Locate a method and edit just that range of code | `uv run --locked --extra tools --extra vllm python -m tools.files.roomkit_outline` |
| [`roomkit_output`](processes/roomkit_output.py) | Retrieve a truncated process log | `uv run --locked --extra tools --extra vllm python -m tools.processes.roomkit_output` |
| [`roomkit_read`](files/roomkit_read.py) | Read a temporary file through an agent | `uv run --locked --extra tools --extra vllm python -m tools.files.roomkit_read` |
| [`roomkit_search`](web/roomkit_search.py) | Search fixture pages through a local server | `uv run --locked --extra tools --extra vllm python -m tools.web.roomkit_search` |
| [`roomkit_shell_background`](processes/roomkit_shell_background.py) | Track a shell command running in the background | `uv run --locked --extra tools --extra vllm python -m tools.processes.roomkit_shell_background` |
| [`roomkit_web`](web/roomkit_web.py) | Fetch a page from a local HTTP server | `uv run --locked --extra tools --extra vllm python -m tools.web.roomkit_web` |
| [`run_process`](processes/run_process.py) | Run a process and collect its output | `uv run --locked --extra tools python -m tools.processes.run_process` |
| [`run_shell`](processes/run_shell.py) | Execute a local shell command | `uv run --locked --extra tools python -m tools.processes.run_shell` |
