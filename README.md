# Domain chatbot (MCP Agents)

A simple Python chatbot that answers domain-availability questions and generates domain suggestions. Two agents, routed by intent, with MCP tools for availability checks. Runs on a local Ollama LLM (`llama3` model).

## Quick start

### 1. Rebuild environment
First, set up a virtual environment with all dependencies:

- **macOS/Linux:**
  ```bash
  ./scripts/rebuild_env.sh
  ```
- **Windows (Git Bash or WSL):**
  ```bash
  ./scripts/rebuild_env.sh
  ```

This script removes any existing `.venv`, creates a new virtual environment, upgrades pip, and installs all dependencies from `requirements.txt`.

### 2. Prerequisites
- Python 3.8+
- [Ollama](https://ollama.com/) installed and running
- Pull the model once: `ollama pull llama3`

### 3. Run the chatbot
- **Web UI:** `streamlit run chatbot_app.py`
- **CLI:** `python run.py`

## How it works (shortly)
- Router: classifies intent (availability vs suggestion) and dispatches.
- Agent A (Availability): uses MCP tools
  - `check_tld` (checks mocked supported TLDs using `supported_tlds` in `config.json`).
  - `check_availability` (checks mocked global availability using `taken_domains` in `config.json`).
- Agent B (Suggestions): single LLM call to propose 3–5 ideas; no MCP tool.
- UI: Streamlit chat with steps for availability; CLI also available.

## Config
- `config.json` lists supported TLDs and taken domains (mock data).

## Notes
- Ollama runs locally; ensure `ollama serve` is running and `llama3` is available.
- Example outputs vary by query; run locally to see responses.

## Example conversations using CLI

**Case1: Supported TLD and Available**
```bash
User: can you check if myawesomepiano.com available?
(Thinking...)

[Thinking steps]:
 - Checking domain: myawesomepiano.com
 - TLD .com supported: True
 - Checking global availability...
Bot: The domain myawesomepiano.com is available.
```

**Case 2: Supported TLD but Taken**
```bash
User: I'd like to know if mypiano.com domain available
(Thinking...)

[Thinking steps]:
 - Checking domain: mypiano.com
 - TLD .com supported: True
 - Checking global availability...
Bot: The domain mypiano.com is already taken.
```

**Case 3: Unsupported TLD**
```bash
User: ok, could you tell me if mypiano.piano available instead?
(Thinking...)

[Thinking steps]:
 - Checking domain: mypiano.piano
 - TLD .piano supported: False
Bot: Sorry, the TLD .piano is not supported by our system.
```

**Case 4: Domain Suggestions**
```bash
User: I would like to generate some domain names for a piano concert hall
(Thinking...)
Bot: Here are some ideas for 'Piano Concert Hall':
 - **HarmonyHalls.com** (Evokes a sense of musical unity)
 - **KeyNotes.io** (Clever play on words and tech focus)
 - **MelodiaHall.com** (Beautiful, melodic sound)
```

**Case 5: question out of scope**
```bash
User: Do you think people would gather in a concert hall named KeyNotes.io?
(Thinking...)
Bot: I'm sorry, I didn't quite catch that. My role is to help you with domain names.

I can **check availability** (e.g., *'Is tastypizza.com free?'*) or **suggest new names** (e.g., *'Names for a tech blog'*).

Would you like to try one of those?
```

### Web UI (Streamlit)

**Case1: Supported TLD and Available**

<img src="figs/Case1_supported_TLD_and_available.png" width="500">

**Case 2: Supported TLD but Taken**

<img src="figs/Case2_supported_TLD_but_taken.png" width="500">

**Case 3: Unsupported TLD**

<img src="figs/Case3_unsupported_TLD.png" width="500">

**Case 4: Domain Suggestions**

<img src="figs/Case4_domain_suggesion.png" width="500">


**Case 5: question out of scope**

<img src="figs/Case5_question_out_of_scope.png" width="500">
