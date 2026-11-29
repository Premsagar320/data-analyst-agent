# Data Analyst Agent

A LangGraph agent that answers plain-English questions about a CSV file. It writes pandas code, runs it in an isolated subprocess, inspects any error, and fixes its own code until it works or hits a retry limit.

![demo](screenshot.png)

## How It Works

`inspect` &rarr; `generate` &rarr; `execute` &rarr; `(error?)` &rarr; `fix` &rarr; back to `execute`. When the code succeeds, or retries run out, it routes to `explain`.

- **inspect**: profile dataset (columns, types, missing values, sample rows). Sets CSV context for tools.
- **generate**: writes pandas code to answer the user query. Can run in ReAct tool-calling mode (`USE_TOOLS=1`) or fixed pipeline mode (`USE_TOOLS=0`).
- **execute**: filters code against a regex denylist (blocked imports, eval, file writes), then runs it in a subprocess with a 15-second timeout.
- **result check**: empty output, NaN, or an empty table counts as a failure even if no exception was raised.
- **fix**: past failures are stored in state `history` and injected into the prompt under a strict "MUST NOT be repeated" block. If the exception message matches the previous attempt (`_last_line`), it terminates early to prevent stuck loops.
- **explain**: synthesizes raw stdout into a plain-English answer, or delivers an honest failure diagnostic if retries were exhausted.

## Execution Modes (`USE_TOOLS`)

The agent supports two execution modes via the `USE_TOOLS` environment variable (default `"1"`):
- `USE_TOOLS=1` (**Tools Mode**): Binds LangChain Core tools (`get_dataframe_summary`, `get_sample_rows`) to Gemini via `bind_tools`, driving an internal ReAct loop where the model can inspect schema and sample rows before writing code.
- `USE_TOOLS=0` (**Fixed Mode**): The original fixed pipeline using direct `ask_llm()` generation without tool calls. Retains the identical graph structure, history tracking, and stale-error short-circuiting.

## Empirical Results: Tool Loop vs. Fixed Pipeline

The two modes were benchmarked head-to-head across 46 total runs using identical questions across three benchmark suites (`basic`, `hard`, and `titanic`). Raw per-run rows are saved to `compare_results.csv` and the summary log to `compare_results.txt`:

| Mode | Accuracy | Mean Latency (s) | Median Latency (s) | Mean Retries | Mean Tool Calls |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **fixed** (`USE_TOOLS=0`) | 23/23 (100.0%) | 8.00s | **2.83s** | 0.00 | 0.00 |
| **tools** (`USE_TOOLS=1`) | 23/23 (100.0%) | **7.08s** | 4.80s | 0.00 | 1.00 |

> **Honest takeaway:** Accuracy was identical on clean benchmarks (100% in both modes). Fixed mode achieved lower median latency (2.83s vs. 4.80s) because it avoids the extra API round-trip of tool execution; tools mode consistently invoked 1 inspection tool call before generating code.

### Messy Data & Repair Loop Benchmark (`eval_messy.py`)

Tested on `data/messy.csv` (30 rows with formatted currency like `"$1,200.00"`, numbers with space padding, missing values, and un-stripped category strings). Raw log saved to `eval_messy_results.txt`:
- **Tools Mode**: 4/5 passed (80.0%), avg 5.59s.
- **Fixed Mode**: 4/5 passed (80.0%), avg 10.17s.
- Both modes successfully parsed `$1,200` currency strings and space-padded numbers. Both failed on an un-stripped whitespace category filter (`category == 'Electronics'` vs. `' Electronics '`), demonstrating that neither mode automatically catches whitespace anomalies without explicit stripping.

## Limitations

- The safety check is a regex denylist plus a subprocess timeout. It is not an OS-level sandbox or container.
- Datasets tested are small (8 rows to 891 rows); real-world production datasets require distributed processing (e.g. DuckDB/Polars).
- Atomic, single-turn query design: no multi-turn conversational memory or LangGraph checkpointer across independent invocations.
- Free-tier LLM API rate limits require exponential backoff on burst traffic.

## Quickstart & Reproduction

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure API key
echo "GEMINI_API_KEY=your_key" > .env

# 3. Launch Web UI
streamlit run app.py
```

### Reproduce Benchmarks
```bash
# Run side-by-side comparison (generates compare_results.csv and compare_results.txt):
python3 compare.py

# Run dirty data benchmark:
python3 eval_messy.py

# Run standalone suites:
python3 eval.py
python3 eval_hard.py
python3 eval_titanic.py
```

## Repository Structure

- `agent.py`: LangGraph state machine, nodes, conditional routing, and `_LoggedApp` wrapper.
- `tools.py`: LangChain `@tool` definitions (`get_dataframe_summary`, `get_sample_rows`).
- `runner.py`: Regex denylist security filtering and subprocess execution.
- `summary.py`: Dataset structural profiling.
- `llm.py`: Google Gemini client (`ChatGoogleGenerativeAI` & `ask_llm` fallback).
- `logger.py`: Telemetry logger writing to `logs/runs.csv` with automatic schema migration.
- `app.py`: Streamlit frontend.
- `compare.py`: Automated head-to-head evaluation across both modes.
- `eval.py`, `eval_hard.py`, `eval_titanic.py`, `eval_messy.py`: Benchmark suites with saved ground-truth text logs.
