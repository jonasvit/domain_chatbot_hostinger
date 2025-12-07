# Domain chatbot

A Python chatbot that answers domain-availability questions and generates domain suggestions. Features two specialized agents routed by intent, with MCP (Model Context Protocol) tools for availability checks. Runs locally using Ollama with the `llama3` model.

## Quick start

### 1. Prerequisites
- Python 3.8+
- [Ollama](https://ollama.com/) installed and running
- Pull the model: `ollama pull llama3`

### 2. Setup environment

Set up a virtual environment with all dependencies:

```bash
# macOS/Linux/Windows (Git Bash or WSL)
./scripts/rebuild_env.sh
```

This script removes any existing `.venv`, creates a new virtual environment, and installs all dependencies from `requirements.txt`.

### 3. Run the chatbot

- **Web UI:** `streamlit run chatbot_app.py`
- **CLI:** `python run.py`

## Architecture

### Overview

```
User Input
    │
    ▼
┌─────────────────────────────────────┐
│         Intent classifier           │
│   (LLM classifies user intent)      │
└───────────┬─────────────────────────┘
            │
    ┌───────┴───────┐
    ▼               ▼
┌─────────┐   ┌─────────────┐
│AVAILABLE│   │ SUGGESTION  │
└────┬────┘   └──────┬──────┘
     │               │
     ▼               ▼
┌─────────────┐ ┌─────────────────┐
│ Availability│ │ Suggestion      │
│ agent (MCP) │ │ agent (LLM only)│
└─────────────┘ └─────────────────┘
```

### Agents

**DomainAvailabilityAgent** (MCP)
- Connects to MCP server and discovers available tools dynamically
- Reads tool descriptions to understand what each tool does
- Decides autonomously which tools to call based on the task
- Uses ReAct pattern: Reason → Act → Observe → Repeat

**DomainSuggestionAgent** (Pure LLM)
- Single LLM call to generate 3-5 creative domain name ideas
- No external tools - just creative generation
- Filters suggestions to only include supported TLDs

### MCP

In this project:

1. **MCP Server** (`domain_chatbot/mcp/server.py`) exposes tools with descriptions
2. **MCP Client** connects to the server and queries available tools
3. **Base Agent** discovers tools at runtime
4. When you add a new tool to the server, agents automatically discover and can use it

**Available MCP tools:**

| Tool | Description |
|------|-------------|
| `check_tld` | Checks if a TLD (e.g., `.com`) is supported for registration |
| `check_availability` | Checks if a specific domain is available |

## Project structure

```
domain_chatbot_hostinger/
├── run.py                    # CLI interface
├── chatbot_app.py            # Streamlit web UI
├── config.json               # Mock data (supported TLDs, taken domains)
├── mcp-inspector.json        # MCP Inspector configuration
├── requirements.txt          # Python dependencies
│
├── domain_chatbot/
│   ├── agents/
│   │   ├── base.py           # Base agent with MCP integration & ReAct pattern
│   │   ├── availability_agent.py  # Domain availability checker (uses MCP)
│   │   └── suggestion_agent.py    # Domain name generator (pure LLM)
│   │
│   ├── chat/
│   │   ├── router.py         # Routes messages to appropriate agent
│   │   └── intent_classifier.py   # LLM-based intent classification
│   │
│   ├── mcp/
│   │   ├── server.py         # MCP server exposing tools
│   │   └── client.py         # MCP client for tool discovery & execution
│   │
│   ├── tools/
│   │   └── availability_tools.py  # Tool implementations (mock data)
│   │
│   └── utils/
│       ├── config.py         # Centralized config loading
│       ├── domain_utils.py   # Domain validation & extraction
│       ├── json_utils.py     # JSON extraction from LLM output
│       └── ollama_client.py  # Ollama LLM wrapper
│
├── scripts/
│   └── rebuild_env.sh        # Environment setup script
│
└── figs/                     # Screenshots for documentation
```

## Configuration

`config.json` contains mock data for testing:

```json
{
    "supported_tlds": [".com", ".ai", ".net", ".org", ".io", ".co", ".tech", ".shop"],
    "taken_domains": ["google.com", "amazon.com", "mypiano.com", ...]
}
```

## Testing MCP tools

Use MCP Inspector to test tools directly without running the full chatbot:

```bash
npx @modelcontextprotocol/inspector python -m domain_chatbot.mcp.server
```

## Example conversations

### CLI examples

**Case 1: Supported TLD and Available**
```
User: can you check if myawesomepiano.com available?

(Thinking...)

[Steps of agent thoughts]
  [Tool] check_tld(tld=.com)
  [Result] supported=True
  [Tool] check_availability(domain=myawesomepiano.com)
  [Result] available=True

Bot: The domain 'myawesomepiano.com' is available for registration.
```

**Case 2: Supported TLD but Taken**
```
User: I'd like to know if mypiano.com domain available

(Thinking...)

[Steps of agent thoughts]
  [Tool] check_tld(tld=.com)
  [Result] supported=True
  [Tool] check_availability(domain=mypiano.com)
  [Result] available=False

Bot: The domain 'mypiano.com' is not available for registration.
```

**Case 3: Unsupported TLD**
```
User: ok, could you tell me if mypiano.piano available instead?

(Thinking...)

[Steps of agent thoughts]
  [Tool] check_tld(tld=.piano)
  [Result] supported=False

Bot: Sorry, we do not support the .piano top-level domain.
```

**Case 4: Domain Suggestions**
```
User: I would like to generate some domain names for a piano concert hall

(Thinking...)

Bot: Here are some domain name ideas for 'Piano Concert Hall':
  - HarmonyHall.com — Evokes musical harmony and venue concept
  - PianoPalace.ai — Combines 'piano' with a regal, high-end vibe
  - MelodyMansion.net — Creates a grand, luxurious atmosphere
```

**Case 5: Out of Scope Question**
```
User: Do you think people would gather in a concert hall named KeyNotes.io?

(Thinking...)

Bot: I am sorry, I didn't catch that. I can help you with the following:

• Check availability - Ask 'Is example.com available?'
• Get suggestions - Ask 'Suggest domains for a tech blog'

What would you like to do?
```

### Web UI (Streamlit)

**Case 1: Supported TLD and Available**

<img src="figs/1.png" width="500">

**Case 2: Supported TLD but Taken**

<img src="figs/2.png" width="500">

**Case 3: Unsupported TLD**

<img src="figs/3.png" width="500">

**Case 4: Domain Suggestions**

<img src="figs/4.png" width="500">

**Case 5: Out of Scope Question**

<img src="figs/5.png" width="500">

## Notes

- Ollama runs locally; ensure `ollama serve` is running
- Example outputs may vary slightly due to LLM non-determinism
- Mock data is used for availability checks (see `config.json`)

