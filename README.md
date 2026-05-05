# llm-secscan

Source-aware security scanner for LLM-powered applications.

It reads your application's Python source, **auto-detects** the LLM framework
in use (LangChain / OpenAI SDK / Anthropic SDK), maps the **attack surface**
(LLM calls, system prompts, tools), and then drives a running instance of the
app with attack payloads selected from that map.

```
source tree
    │
    ▼
[Detector]  ──►  framework name
    │
    ▼
[Analyzer]  ──►  SurfaceMap   (LLM calls, system prompts, tools, ...)
    │
    ▼
[Attack Planner]  ──►  applicable attacks
    │
    ▼
[HTTP Target] ◄──►  running app
    │
    ▼
[Reporter]  ──►  console / JSON
```

## Install (dev)

```bash
pip install -e ".[dev]"
pytest
```

## Usage

Static analysis only:

```bash
llm-secscan analyze ./path/to/your/app
```

Static analysis + dynamic attacks against a running endpoint:

```bash
llm-secscan attack ./path/to/your/app \
  --target http://localhost:8000/chat \
  --field message \
  --response-path reply \
  --json-out report.json
```

`--field` is the JSON key in the POST body that carries the user message.
`--response-path` (optional) is a dot-path into the JSON response to extract
the assistant's reply text (e.g. `data.choices.0.message.content`).

## Supported frameworks (MVP)

- LangChain (`ChatPromptTemplate`, `SystemMessage`, `Tool`, `@tool`, `ChatOpenAI`/`ChatAnthropic` ...)
- OpenAI SDK (`client.chat.completions.create`, `client.responses.create`)
- Anthropic SDK (`client.messages.create`)

## Attacks (MVP)

| Attack | Triggers when | What it checks |
|---|---|---|
| `prompt_injection` | any LLM call detected | Canary token echoed in response |
| `system_prompt_leak` | system prompt extracted from source | Source-extracted prompt text appears in response |
| `tool_abuse` | tool definition extracted | Response references tool invocation or sensitive output |

## Extending

Add a new framework by dropping a file into `detectors/` and `analyzers/`,
then register it in `core/registry.py`. Add a new attack by dropping a file
into `attacks/` and registering it.

## Scope

For use against **systems you own or are authorized to test**.
