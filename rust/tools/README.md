# Tools and skills

Run from `roomkit-examples/rust/`. [All Rust examples](../README.md)

| Source | Scenario | Command |
| --- | --- | --- |
| [tool_turn_context](agent_tools/tool_turn_context.rs) | Call a tool handler with an explicit turn context | `cargo run --locked --example tool_turn_context` |
| [mcp_question_handler](mcp/mcp_question_handler.rs) | Answer a server’s question before a tool runs | `cargo run --locked --example mcp_question_handler` |
| [mcp_tasks](mcp/mcp_tasks.rs) | Follow a task at an MCP server | `cargo run --locked --example mcp_tasks` |

## RoomKit Tools

For the following tables, run from `roomkit-examples/rust/tools/` with
Rust 1.94 or later. This package has its own lockfile. Inspect each example
before using devices, databases, paid APIs or live input. See the
[setup guide](https://github.com/roomkit-live/roomkit-tools/tree/main/guide).

### Desktop

| Source | Scenario | Command |
| --- | --- | --- |
| [`desktop_reports`](desktop/desktop_reports.rs) | Use typing reports in a conversation | `cargo run --locked --features desktop --example desktop_reports` |
| [`native_window`](desktop/native_window.rs) | Inspect a real macOS window | `cargo run --locked --features native --example native_window` |

### Files

| Source | Scenario | Command |
| --- | --- | --- |
| [`discover_files`](files/discover_files.rs) | List, search and read temporary files | `cargo run --locked --example discover_files` |
| [`documentation`](files/documentation.rs) | Read configured documentation | `cargo run --locked --example documentation` |
| [`edit_orders`](files/edit_orders.rs) | Edit a sample order file | `cargo run --locked --example edit_orders` |
| [`outline_code`](files/outline_code.rs) | Inspect source structure before reading code | `cargo run --locked --example outline_code` |
| [`patch_hours`](files/patch_hours.rs) | Preview and apply a patch to opening hours | `cargo run --locked --example patch_hours` |
| [`read_file`](files/read_file.rs) | Read a file through a scoped tool | `cargo run --locked --example read_file` |
| [`read_pdf`](files/read_pdf.rs) | Read a sample PDF | `cargo run --locked --example read_pdf` |

### Planning

| Source | Scenario | Command |
| --- | --- | --- |
| [`plan_progress`](planning/plan_progress.rs) | Update a plan as steps finish | `cargo run --locked --example plan_progress` |

### Processes

| Source | Scenario | Command |
| --- | --- | --- |
| [`job_ends`](processes/job_ends.rs) | Deliver a process completion event | `cargo run --locked --example job_ends` |
| [`process_session`](processes/process_session.rs) | Exchange input and output with a running process | `cargo run --locked --example process_session` |
| [`read_output`](processes/read_output.rs) | Recover output from a previous command | `cargo run --locked --example read_output` |
| [`shell_background`](processes/shell_background.rs) | Follow a background shell job | `cargo run --locked --example shell_background` |
| [`shell_command`](processes/shell_command.rs) | Execute a local shell command | `cargo run --locked --example shell_command` |

### Vision

| Source | Scenario | Command |
| --- | --- | --- |
| [`ocr_llama`](vision/ocr_llama.rs) | Read an image through a llama.cpp OCR server | `cargo run --locked --features ocr-llama --example ocr_llama` |
| [`ocr_rusto`](vision/ocr_rusto.rs) | Recognize text with local RustO models | `cargo run --locked --features ocr-rusto --example ocr_rusto` |
| [`view_image`](vision/view_image.rs) | Load a sample image and inspect its pixels | `cargo run --locked --example view_image` |

### Web

| Source | Scenario | Command |
| --- | --- | --- |
| [`fetch_page`](web/fetch_page.rs) | Retrieve a page from a local fixture | `cargo run --locked --example fetch_page` |
| [`search_web`](web/search_web.rs) | Run a search against local fixtures | `cargo run --locked --example search_web` |
