# Bug-fixing agent

[![CI](https://github.com/kareemabdelrazek02/bugfix-agent/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/kareemabdelrazek02/bugfix-agent/actions/workflows/ci.yml)

An AI agent that fixes bugs in small Python projects, and a benchmark that measures how well it does.

You give it a project and a bug report. It reads the code, changes it, runs the tests and shows you the fix. It works on a copy, so your project is not changed.

```
$ python -m bugfix_agent demo-shop "The discount makes the total higher instead of lower"

Changes:
--- a/cart.py
+++ b/cart.py
@@ -1,2 +1,2 @@
 def total(prices, discount):
-    return sum(prices) + discount
+    return sum(prices) - discount

Tests passed: yes
```

## Results

Gemini 3.5 Flash-Lite solved **10 of 10** benchmark cases in one run on 30 December 2026, with a limit of 30 steps per case.

| Case | Bug | Result | Steps | Tokens |
|---|---|---|---:|---:|
| `coupon_rules` | Coupons are applied in the wrong order | solved | 15 | 24,009 |
| `csv_export` | Quotes and line breaks damage the exported file | solved | 12 | 14,089 |
| `log_search` | The last day of a search is missing | solved | 10 | 13,532 |
| `pagination` | The last page cannot be reached | solved | 8 | 7,847 |
| `price_cache` | Old prices are shown after a change | solved | 13 | 18,139 |
| `room_booking` | Back-to-back bookings are refused | solved | 12 | 14,890 |
| `subscription_dates` | Subscriptions fail in shorter months | solved | 8 | 9,808 |
| `task_order` | Tasks run before the tasks they need | solved | 10 | 12,611 |
| `undo_history` | Redo restores old text after a new edit | solved | 9 | 10,588 |
| `user_settings` | One user's settings appear for other users | solved | 18 | 30,834 |
| **Average** | | | **11.5** | **15,635** |

A step is one request to the LLM. The numbers come from [the saved results of this run](benchmark/results/2026-12-30_16-53-29.json). The result shows that the system works, but not where its limits are:

- The cases are small programs with one or two source files, written for this project.
- A perfect score means that they are too easy to compare strong models.
- It is a single run, and LLM results can differ between runs.

## How it works

```
Bug report
    |
Agent loop  <->  LLM (decides the next step)
    |
Tool server (MCP): read a file, search the code, edit a file, run the tests
    |
Workspace (a copy of the project)
```

| Part | File | Task |
|---|---|---|
| Agent loop | `agent.py` | A LangGraph graph that sends the conversation to the LLM, runs the tools it asks for and repeats until it is done or out of steps |
| LLM | `llm.py` | Creates the model and retries after rate limits, overloaded servers and lost connections |
| Tool server | `server.py`, `tools.py` | Offers the four tools through the Model Context Protocol (MCP) |
| Workspace | `workspace.py` | Copies the project and refuses paths outside the copy, including symlinks that lead out |
| Trace | `trace.py` | Saves every step with its time and token use as JSON lines |
| Benchmark | `benchmark.py` | Runs the cases and scores them |

### Design decisions

- **The LLM's claim of success does not count.** After the loop, the program runs the tests itself.
- **An edit must match exactly one place.** Otherwise the tool refuses it and explains why, so the LLM can try again with more context.
- **The benchmark uses hidden tests.** In every case, the project's own tests pass despite the bug. The agent never sees the tests that decide the score.
- **The agent cannot improve its score by changing tests.** The original tests are restored before scoring.
- **LLM errors are not counted as failures.** An overloaded server says nothing about the agent.

## Getting started

You need Python 3.12 or newer and a [Gemini API key](https://aistudio.google.com/apikey).

```bash
git clone https://github.com/kareemabdelrazek02/bugfix-agent.git
cd bugfix-agent
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env    # then add your key to .env
```

Fix a bug:

```bash
python -m bugfix_agent path/to/project "Description of the bug"
```

Run the whole benchmark, or only some cases:

```bash
python -m bugfix_agent.benchmark
python -m bugfix_agent.benchmark pagination task_order
```

Run the tests, which need no API key:

```bash
pytest
```

### Other models

`--model` accepts any `provider:model` name that LangChain supports, after you install the provider's package. For example, with `pip install langchain-ollama`:

```bash
python -m bugfix_agent.benchmark --model ollama:qwen3:4b
```

So far, only Gemini models have been tested in real runs.

## Limitations

- **The workspace is not a sandbox.** It checks the paths given to the tools, but the project's tests run as normal code on your computer. Only use projects you trust.
- **It only works on Python projects that use pytest** and whose dependencies are installed in the same environment.
- **The code is sent to the LLM provider.** Do not use it with confidential code unless the provider's terms allow it.
- **Secret files:** `.env` files are left out of the workspace, but other secrets, such as keys in the code or a `credentials.json`, are not detected, so remove them before you run the agent.
