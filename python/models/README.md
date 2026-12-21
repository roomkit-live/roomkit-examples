# Models

Choose a provider and configure model requests. [All Python examples](../README.md)

Run from `roomkit-examples/python/`. Check the source for credentials, devices,
extra software and arguments before running an example.

Chat examples use `roomkit_providers.llm` and the `providers` extra. The
named extras still work for existing commands. In examples that combine chat
with vision or speech, keep the additional extras listed in the example.
The OpenAI and Anthropic chat examples read `OPENAI_BASE_URL` and
`ANTHROPIC_BASE_URL` unless they specify their own endpoint. Only use trusted
gateways, which receive the API key and conversation. The Google demos stop
before sending a request if a custom gateway would be ignored. For Vertex,
run `models.gemini_vertex_ai` with the Google Cloud project configured.

The application owns a chat client and can share it between channels.
Close it after the room shuts down. Examples with several clients use
`@with_chat_clients` from [shared.chat](../shared/chat.py) and register each
client with `clients.own(...)`. Voice examples call `clients.close_kit_first(kit)`
as soon as they create the kit, so even a microphone setup failure shuts
down the room before releasing the client. A client passed into a tool demo's `run()`
remains the caller's responsibility.

For a local check without credentials, run these from `python/`.

```bash
uv run --locked --extra providers python -m models.providers.local_server
uv run --locked --extra providers python -m models.openai_responses_token_source
```

The first example exercises whole and streaming replies. The second refreshes
a bearer token across a tool call and demonstrates a signed-out request.
`openai_outbound_policy` applies the same HTTP transport policy to native chat
and SDK image generation. It checks each destination before connecting.

| Source | Scenario | Launch command |
| --- | --- | --- |
| [ai_router_local_or_hosted](ai_router_local_or_hosted.py) | Each turn on a local or a hosted model, picked by a router (RFC §6.4) | `uv run --locked python -m models.ai_router_local_or_hosted` |
| [anthropic_ai](anthropic_ai.py) | Anthropic AI example — Claude over the native Anthropic provider | `uv run --locked --extra providers python -m models.anthropic_ai` |
| [azure_ai](azure_ai.py) | Azure AI Studio provider example | `uv run --locked --extra providers python -m models.azure_ai` |
| [cerebras_ai](cerebras_ai.py) | Cerebras assistant using RoomKit's shared OpenAI-compatible transport | `uv run --locked --extra providers python -m models.cerebras_ai` |
| [deepseek_ai](deepseek_ai.py) | Interactive DeepSeek CLI — chat with a DeepSeek model through the full pipeline | `uv run --locked --extra providers python -m models.deepseek_ai` |
| [gemini_vertex_ai](gemini_vertex_ai.py) | Gemini on Vertex AI example — regional endpoint, no data retention | `uv run --locked --extra providers python -m models.gemini_vertex_ai` |
| [kimi_ai](kimi_ai.py) | Kimi with a tool: a round's reasoning goes back to the model, on Kimi's API or on a server of your own | `uv run --locked --extra providers python -m models.kimi_ai` |
| [list_models](list_models.py) | Compare native catalogs and optional live model lists | `uv run --locked --extra providers python -m models.list_models` |
| [litellm_ai](litellm_ai.py) | Interactive LiteLLM proxy CLI — chat through your AI gateway's models | `uv run --locked --extra providers python -m models.litellm_ai` |
| [meta_ai](meta_ai.py) | Interactive Meta Muse CLI — chat with Spark, Wonder or Ember through the pipeline | `uv run --locked --extra providers python -m models.meta_ai` |
| [minimax_ai](minimax_ai.py) | MiniMax with a tool: a round's reasoning goes back to the model, on MiniMax's API or on a server of your own | `uv run --locked --extra providers python -m models.minimax_ai` |
| [mistral_ai](mistral_ai.py) | Interactive Mistral CLI — chat with reasoning (thinking) streamed live | `uv run --locked --extra providers python -m models.mistral_ai` |
| [ollama_ai](ollama_ai.py) | Ollama AI example — AI-powered assistant via Ollama's native API | `uv run --locked --extra providers python -m models.ollama_ai` |
| [ollama_cli](ollama_cli.py) | Interactive CLI test bed for the Ollama provider | `uv run --locked --extra providers python -m models.ollama_cli` |
| [ollama_think_levels](ollama_think_levels.py) | Ollama thinking-effort benchmark | `uv run --locked --extra providers python -m models.ollama_think_levels` |
| [openai_ai](openai_ai.py) | OpenAI AI example — AI-powered assistant using OpenAI GPT | `uv run --locked --extra providers python -m models.openai_ai` |
| [openai_compatible_tool_effort](openai_compatible_tool_effort.py) | Reasoning effort on a tool turn, on an OpenAI-compatible server | `uv run --locked --extra providers python -m models.openai_compatible_tool_effort` |
| [openai_outbound_policy](openai_outbound_policy.py) | An outbound policy on an OpenAI-compatible provider, through transport= | `uv run --locked --extra openai python -m models.openai_outbound_policy` |
| [openai_responses_token_source](openai_responses_token_source.py) | OpenAI's Responses API, its bearer token from a host's renewable source | `uv run --locked --extra providers python -m models.openai_responses_token_source` |
| [openrouter_ai](openrouter_ai.py) | Interactive OpenRouter CLI — chat through any of 300+ models, one key | `uv run --locked --extra providers python -m models.openrouter_ai` |
| [ovhcloud_olala](ovhcloud_olala.py) | OVHcloud Olala -- chat with Olala 1.0 mini, its reasoning shown, calling tools | `uv run --locked --extra providers python -m models.ovhcloud_olala` |
| [polargrid_ai](polargrid_ai.py) | PolarGrid AI example — Canadian-hosted chat completions | `uv run --locked --extra providers python -m models.polargrid_ai` |
| [qwen_ai](qwen_ai.py) | Interactive Qwen CLI — chat with a Qwen model through the full pipeline | `uv run --locked --extra providers python -m models.qwen_ai` |
| [vllm_huggingface](vllm_huggingface.py) | VLLM + HuggingFace — chat with any local HuggingFace model | `uv run --locked --extra providers python -m models.vllm_huggingface` |
| [xai_ai](xai_ai.py) | Interactive xAI (Grok) CLI — chat with a Grok model through the full pipeline | `uv run --locked --extra providers python -m models.xai_ai` |

## RoomKit Providers

| Source | Scenario | Command |
| --- | --- | --- |
| [`ergo_chat`](providers/ergo_chat.py) | [Stream Amazon Ergo](#amazon-ergo) via Bedrock or Vercel | `uv run --locked --extra providers python -m models.providers.ergo_chat "What causes an eclipse?"` |
| [`local_server`](providers/local_server.py) | Send an OpenAI-compatible request to a local test server | `uv run --locked --extra providers python -m models.providers.local_server` |
| [`uzu_chat`](providers/uzu_chat.py) | Stream a local model response on Apple silicon | `uv run --locked --extra providers python -m models.providers.uzu_chat` |

### Amazon Ergo

Set `AWS_BEARER_TOKEN_BEDROCK` to a Bedrock API key in your environment.
The example sends one billable prompt to the Ohio endpoint (`us-east-2`)
and prints the answer as it arrives. The `us.amazon.ergo-1.0` inference
profile keeps processing in the US. Use `--region` to select another endpoint.

```sh
uv run --locked --extra providers python -m models.providers.ergo_chat "Combien font deux plus trois ?"
```

To try the same question through Vercel AI Gateway, set `AI_GATEWAY_API_KEY`
and add `--vercel`. This route uses `amazon/ergo-1.0` and restricts the
gateway to Bedrock. Each route reads only its own key.

```sh
uv run --locked --extra providers python -m models.providers.ergo_chat --vercel "Combien font deux plus trois ?"
```
