# Memoria long-term memory for CrewAI

CrewAI crews forget everything when a run ends. This starter gives a
crew a long-term memory that survives between runs, is signed by your
Memoria account, and can be verified by anyone with the receipt.

It provides two CrewAI tools:

- `memoria_save` saves a fact with its reason and topic, and returns a
  signed receipt.
- `memoria_find` recalls facts saved by earlier runs, with a
  verification status on every result.

## Setup

You need a Memoria account from https://www.memoriaagent.site and your
API key. It starts with `mem_`. Keep it private, like a password.

```bash
pip install -r requirements.txt
export MEMORIA_API_KEY=mem_your_own_key
```

## Use it in a crew

```python
from crewai import Agent
from memoria_crewai import memoria_tools

keeper = Agent(
    role="Team memory keeper",
    goal="Remember team decisions across runs",
    backstory="You keep the team's long-term memory in Memoria.",
    tools=memoria_tools(),
)
```

A full crew example is in `crew_example.py`. It also needs an LLM key
for CrewAI itself, for example `OPENAI_API_KEY`.

## Cross-run proof without an LLM

This test uses two separate processes. The second process knows
nothing except the API key.

```bash
python3 demo_cross_run.py save
python3 demo_cross_run.py recall
```

Run 1 saves: "the launch code word is kestrel". It prints the memory
ID, `verification: verified`, and writes `receipt.json`.

Run 2 starts fresh, searches Memoria, finds the fact from run 1, and
prints PASS. That is the whole point: run 1 saved it, run 2
remembered it.

Our own test output is in `TEST-OUTPUT.md`, and the real receipt from
that test is in `receipt.json`. The receipt starts as
`waiting_for_batch` and becomes anchored on chain in the next hourly
batch. Verify it any time with:

```bash
memoria-agent receipt verify receipt.json
```

## How it works

`memoria_crewai.py` is a small MCP client for
`https://www.memoriaagent.site/mcp`. It sends `initialize`, then
`notifications/initialized`, reuses the `Mcp-Session-Id` header, and
calls the `save_memory` and `find_memory` tools. No extra `/mcp` at
the end of the address, that is the most common setup mistake.

## License

MIT
