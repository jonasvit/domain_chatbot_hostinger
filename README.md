# Domain Chatbot (MCP Agents)

Lightweight Python chatbot that answers domain-availability questions and generates domain suggestions. Two agents, routed by intent, with MCP tools for availability checks. Runs on a local Ollama LLM (`llama3` model).

## Quick Start

### 1. Rebuild Environment
First, set up a fresh virtual environment with all dependencies:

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

### 3. Run the Chatbot
- **Web UI:** `streamlit run chatbot_app.py`
- **CLI:** `python run.py`

## How It Works (short)
- Router: classifies intent (availability vs suggestion) and dispatches.
- Agent A (Availability): uses MCP tools
  - `check_tld` (supported TLDs from `config.json`)
  - `check_availability` (mock global check using `taken_domains` in `config.json`)
- Agent B (Suggestions): single LLM call to propose 3–5 ideas; no MCP tool needed per requirements.
- UI: Streamlit chat with steps for availability; CLI also available.

## Config
- `config.json` lists supported TLDs and taken domains (mock data).

## Requirements Coverage (from handbook)
- Two agents: availability (with two MCP tools) and suggestions ✔️
- Router sends availability queries to Agent A, suggestion queries to Agent B ✔️
- Mocked checks (no real registrar calls) ✔️
- Simple UI (CLI + Streamlit) ✔️

## Notes
- Ollama runs locally; ensure `ollama serve` is running and `llama3` is available.
- Example outputs vary by query; run locally to see responses.
