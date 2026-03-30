# MicroSaaS Factory — Learnings & Post-Mortem

> Everything we learned building the M1 (YouTube Scraper) and M2 (Pain Point Extractor) agents. Mistakes, fixes, and rules for the future.

---

## Table of Contents
1. [Platform Policy Pivot (Reddit → YouTube)](#1-platform-policy-pivot)
2. [Search Query Design](#2-search-query-design)
3. [Local LLM Limitations](#3-local-llm-limitations)
4. [OpenCode CLI Integration on Windows](#4-opencode-cli-integration-on-windows)
5. [Code Bugs & Silent Failures](#5-code-bugs--silent-failures)
6. [Keyword Filtering Design](#6-keyword-filtering-design)
7. [Diagnostics Checklist](#7-diagnostics-checklist)
8. [Architecture Decisions](#8-architecture-decisions)

---

## 1. Platform Policy Pivot

### What Happened
We originally planned to scrape Reddit using PRAW (Python Reddit API Wrapper) as specified in the PRD. During credential setup, we discovered Reddit's **Responsible Builder Policy** (updated 2026) which:
- Requires **explicit written approval** for any commercial use of Reddit data.
- Prohibits using scraped data for AI/ML processing without approval.
- Strictly bans posting "substantially similar content" across multiple subreddits (which would have killed M5 — Distribution Agent).

### The Fix
Pivoted to **YouTube Data API v3**. YouTube comments on tutorial and review videos contain the exact same "pain signal" data. The API is more permissive for our use case.

### Rule for the Future
> **Always check the platform's developer policy BEFORE writing any code.** Don't assume an API is open just because a Python library exists for it. Read the Terms of Service page, not just the API docs.

### Credentials Comparison

| | Reddit (PRAW) | YouTube Data API |
|---|---|---|
| Credentials needed | Client ID, Client Secret, User Agent | Single API Key |
| Setup complexity | Create "script" app at reddit.com/prefs/apps | Enable API in Google Cloud Console |
| Commercial use | Requires written approval | Allowed within quota |
| Daily limits | 60 requests/min | 10,000 units/day |

---

## 2. Search Query Design

### Mistake: Literal Placeholder Left in Query
The original `config.py` contained:
```python
"why is [tool] so expensive"  # ← literal [tool] never replaced!
```
YouTube interpreted `[tool]` as a generic search term and returned videos about physical woodworking tools, rotary tools, and retail shoplifting. This injected **~200 completely irrelevant comments** about pencil sharpeners, Woodpecker brand tools, and Home Depot theft into our dataset.

### The Garbage In, Garbage Out Chain
```
Bad query → Wrong videos → Irrelevant comments → LLM extracts nonsense pain points
```
The entire M2 output was about "expensive physical tools" instead of software problems because the source data was contaminated.

### The Fix
Replaced all queries with explicit, software-specific searches:
```python
# ❌ BAD — vague, returns physical tools
"why is [tool] so expensive"

# ✅ GOOD — explicitly targets software/SaaS
"why is project management software so complicated"
"best free tool for tracking freelance expenses"
"alternative to Notion for simple note taking"
```

### Rules for the Future
> 1. **Never leave placeholder brackets `[X]` in production queries.** Always replace them with real values or remove the query.
> 2. **Manually verify search results before scraping comments.** Run each query on YouTube in a browser first. If the top 5 videos aren't about software, the query is wrong.
> 3. **Be domain-specific.** Generic queries like "best tool" will return hardware content. Always include "software", "app", "SaaS", or a specific product name.

---

## 3. Local LLM Limitations

### Mistake: Using a Code Model for Analytical Reasoning
We used `qwen2.5-coder:7b` via Ollama to extract pain points from scraped YouTube comments. This failed in two distinct ways:

#### Failure 1: Safety Filter Refusal
The first attempt used `ollama.chat()` with a system prompt containing phrases like "SaaS product manager" and "market researcher."
```python
# ❌ Triggered Qwen's safety filter
ollama.chat(
    model="qwen2.5-coder:7b",
    messages=[
        {"role": "system", "content": "You are an expert SaaS product manager..."},
        {"role": "user", "content": compiled_comments}
    ]
)
# Response: "I'm sorry, but I can't assist with that."
```

#### Failure 2: Garbage Output
The second attempt used `ollama.generate()` which avoided the safety filter, but the model:
- Only extracted 5 pain points (asked for 10)
- All 5 were about physical tools (woodworking, retail theft)
- Ignored the actual software-related comments entirely
- Used video titles as "example comments" instead of actual comment text

#### Why It Failed
- `qwen2.5-coder:7b` is optimized for **code generation**, not text analysis or business reasoning
- A 7B parameter model lacks the context window and reasoning depth to process 34KB of unstructured JSON and extract nuanced business insights
- Coding models have different safety filters that can trigger on non-coding prompts

### The Fix
Switched to **OpenCode CLI** which connects to frontier models (like minimax2.5-zen) that are much better at analytical reasoning over large text.

### Rules for the Future
> 1. **Match the model to the task.** Code models are for code. Use general-purpose or reasoning models for text analysis.
> 2. **Don't use sub-13B models for complex extraction tasks.** They lack the reasoning capacity for multi-step analysis over large inputs.
> 3. **Always check the output on the first run.** Don't assume "0 pain points extracted" means "no pain points exist" — it means the model failed silently.
> 4. **`ollama.chat()` with system prompts can trigger safety filters** on coding models. Use `ollama.generate()` with a single combined prompt as a fallback, or better yet, use the right model class entirely.

### Ollama API Notes
| Method | Best For | Gotcha |
|---|---|---|
| `ollama.chat()` | Multi-turn conversations | System prompts can trigger safety filters on some models |
| `ollama.generate()` | Single-shot tasks | No system prompt separation, but more reliable for non-chat tasks |
| `format="json"` | Forcing JSON output | Works well but model must be smart enough to produce valid JSON |

---

## 4. OpenCode CLI Integration on Windows

### Mistake 1: `subprocess` Can't Find `.ps1` Scripts
OpenCode is installed via npm and exists as a PowerShell script:
```
C:\Users\admin\AppData\Roaming\npm\opencode.ps1
```
Python's `subprocess.run(["opencode", "run", ...])` searches for `.exe` files by default and throws `FileNotFoundError`.

### Fix
Use `shell=True` which runs the command through PowerShell, which knows how to resolve `.ps1` scripts:
```python
# ❌ FAILS — subprocess can't find .ps1 files
subprocess.run(["opencode", "run", "--quiet", prompt])

# ✅ WORKS — shell=True runs through PowerShell
subprocess.run(f'opencode run "{prompt}"', shell=True)
```

### Mistake 2: CLI Argument Length Limit
Windows has an **8,191 character limit** for command-line arguments. Our original approach tried to pass 34KB of raw JSON as a CLI argument:
```python
# ❌ FAILS — 34,000 chars exceeds Windows 8,191 char limit
subprocess.run(f'opencode run --quiet "{entire_json_blob}"', shell=True)
```

### Fix
Instead of passing the data through the CLI, we pass a **short prompt** (~780 chars) that tells OpenCode to read the file from disk:
```python
# ✅ WORKS — short prompt, OpenCode reads the file itself
prompt = f'Read the JSON file at "{M1_OUTPUT_FILE}". Extract pain points...'
subprocess.run(f'opencode run "{prompt}"', shell=True)
```

### Mistake 3: Wrong CLI Flags
We used `--quiet` which doesn't exist for `opencode run`. The OpenCode help output showed:
```
opencode run [message..]
Positionals:
  message  message to send    [array] [default: []]
```
There is no `--quiet` flag for the `run` subcommand. It is only available for other subcommands.

### Fix
Remove the `--quiet` flag entirely. The `run` subcommand takes a positional message argument.
```python
# ❌ --quiet doesn't exist for "run"
f'opencode run --quiet "{prompt}"'

# ✅ Just pass the message
f'opencode run "{prompt}"'
```

### Mistake 4: Nested Quotes Break the Shell Command
The prompt contains double quotes (for file paths), which conflict with the outer double quotes wrapping the entire prompt in the shell command:
```python
# ❌ Nested quotes break the command
f'opencode run "Read file at "C:\path\to\file.json"..."'
```

### Fix (Still Needs Implementation)
Escape inner quotes or use single quotes for the outer wrapper.

### Diagnostic Command
When integrating any CLI tool via `subprocess`, always run this first:
```powershell
(Get-Command opencode).Source
# Returns: C:\Users\admin\AppData\Roaming\npm\opencode.ps1
```
This tells you exactly what type of executable it is and whether `subprocess` can find it.

### Rules for the Future
> 1. **Always check `(Get-Command tool).Source` on Windows** before using `subprocess`. If it's a `.ps1` file, you need `shell=True`.
> 2. **Never pass large data as CLI arguments.** Windows has an 8,191 char limit. Write to a temp file and pass the path, or have the tool read the file.
> 3. **Always run `tool --help` or `tool subcommand --help`** before assuming flags exist. Don't guess at CLI syntax.
> 4. **Always print stdout AND stderr** from subprocess calls during development. Silent failures are the worst kind.

---

## 5. Code Bugs & Silent Failures

### Bug: Broken Stats Counter (Silent)
```python
# ❌ This always returns 0 — iterating over an empty list []
"videos_scanned": sum(len(search_videos(yt, q, 0)) for q in [])
```
This line was supposed to track how many videos were scanned, but it iterates over an empty list `[]`, so it always returns 0. It never threw an error — it just silently reported wrong data.

### Fix
Track the count with a simple counter variable during the main loop:
```python
total_videos = 0
for query in SEARCH_QUERIES:
    videos = search_videos(yt, query, MAX_VIDEOS_PER_QUERY)
    total_videos += len(videos)  # ← count as we go
```

### Rules for the Future
> 1. **Never compute stats in a separate pass.** Track them during the main processing loop.
> 2. **Sanity-check output files after first run.** Open the JSON and verify stats make sense (e.g., `videos_scanned` should not be 0 if you just scraped 25 videos).
> 3. **Add assertions for critical stats** during development: `assert total_videos > 0, "No videos scanned!"`

---

## 6. Keyword Filtering Design

### Problem: False Positives
Our original `PAIN_KEYWORDS` list included very generic phrases:
```python
# ❌ Too broad — matches non-pain comments
"i need"        # matches "Thank you, this is what I need"
"alternative"   # matches "An up-and-coming alternative is SmartSuite. Love it!"
"why is"        # matches "Why is the person bald? While sketching"
"hard to"       # matches "hard to understand this kiwi" (accent complaint)
```

### Fix: Tighten Keywords
```python
# ✅ More specific — fewer false positives
"i need a"          # requires the article "a" → more intentional
"alternative to"    # requires "to" → signals switching away from something
"too expensive"     # "too" adds intensity
"hard to use"       # specifically about usability
"overly complicated"
"gave up on"
"switched from"
```

### The Deeper Lesson
Client-side keyword filtering is a **pre-filter**, not the final analysis. It should be generous (catch ~80% of relevant comments + some noise) because the LLM in M2 will do the real semantic analysis. The goal is to reduce the data volume from 1,500 comments to ~30-80 before sending to the LLM.

### Rules for the Future
> 1. **Keywords should be 2-3 word phrases**, not single words. Single words like "hate" match too many irrelevant contexts.
> 2. **Test keywords manually.** Search YouTube comments for each keyword and see if the matches are relevant.
> 3. **It's okay to be slightly too generous.** The LLM in M2 can filter noise. It's worse to miss real pain points than to include some irrelevant ones.

---

## 7. Diagnostics Checklist

Run these checks before and after every major step:

### Before Writing Any Code
- [ ] **Read the platform's developer policy** (Terms of Service, API limits, commercial use rules)
- [ ] **Check API quotas and costs** (YouTube: 10,000 units/day, `search.list` costs 100 units)
- [ ] **Verify credentials work** with a minimal test script before building the full pipeline
- [ ] **Run `tool --help`** for every CLI tool you plan to call via subprocess

### After M1 (Scraper) Runs
- [ ] **Open the output JSON** and manually read 5-10 comments. Are they about software?
- [ ] **Check stats:** `videos_scanned > 0`, `pain_comments > 0`, `total_comments > pain_comments`
- [ ] **Verify no irrelevant video titles** (woodworking, cooking, etc.) in the results
- [ ] **Check for duplicate comments** across videos (same user posting the same comment)

### After M2 (Extractor) Runs
- [ ] **Read every extracted pain point.** Do they make sense as software problems?
- [ ] **Check `example_comments`** — are they actual quotes from the data, or hallucinations?
- [ ] **Verify `market_hint`** — is the proposed SaaS idea realistic and distinct from existing tools?
- [ ] **Count the results** — did it return the requested number (10), or fewer?

### When subprocess Fails on Windows
```powershell
# 1. Find where the tool is installed
(Get-Command toolname).Source

# 2. Check if it's .exe, .cmd, .ps1, or .bat
dir C:\Users\admin\AppData\Roaming\npm\toolname*

# 3. If .ps1 → use shell=True in subprocess
# 4. If .cmd → subprocess should find it, check PATH
# 5. Print both stdout and stderr from subprocess for debugging
```

---

## 8. Architecture Decisions

### What Worked Well
| Decision | Why It Worked |
|---|---|
| Separate scripts per module (`m1_scraper.py`, `m2_extractor.py`) | Easy to debug, re-run, and develop independently |
| Centralized `config.py` | One place to change queries, paths, and API keys |
| Output to an external folder (`OUTPUT_MS_factory`) | Keeps generated data separate from source code |
| JSON as the intermediate format | Human-readable, easy to inspect, easy to pipe between modules |
| `.env` for credentials | Standard pattern, keeps secrets out of code |

### What Didn't Work
| Decision | Why It Failed | Better Approach |
|---|---|---|
| Using a coding model (qwen2.5-coder) for text analysis | Wrong model class for the task | Use a general-purpose or reasoning model |
| Passing raw JSON via CLI arguments | Exceeds Windows char limit | Have the tool read the file from disk |
| Using `subprocess` without `shell=True` on Windows | Can't find npm-installed `.ps1` scripts | Always use `shell=True` for npm tools |
| Generic keyword filters | Too many false positives | Use 2-3 word phrases, test manually first |
| Not verifying M1 output before running M2 | Garbage in → garbage out | Always manually inspect intermediate outputs |

### YouTube Data API Cost Breakdown
```
Daily quota: 10,000 units

Per M1 run (5 queries × 5 videos):
  search.list:          5 calls × 100 units = 500 units
  commentThreads.list: 25 calls ×   1 unit  =  25 units
  Total:                                      525 units/run

Remaining daily budget: 9,475 units (~18 more M1 runs)
```

---

## Summary of All Mistakes (Chronological)

| # | Mistake | Impact | Root Cause | Fix |
|---|---|---|---|---|
| 1 | Planned Reddit scraping without checking policy | Wasted time on credentials setup | Assumed API = permission | Check ToS first |
| 2 | Left `[tool]` placeholder in search query | Contaminated M1 data with hardware content | Copy-paste without review | Always replace placeholders |
| 3 | Used `qwen2.5-coder:7b` for text analysis | M2 produced garbage output | Wrong model class | Use reasoning models for analysis |
| 4 | `ollama.chat()` system prompt triggered safety filter | Model refused to respond | Coding models have strict filters | Use `ollama.generate()` or a different model |
| 5 | Broken `videos_scanned` stat (`sum(... for q in [])`) | Silent wrong data in output | Clever one-liner that does nothing | Use simple counters |
| 6 | Generic pain keywords (`"i need"`, `"alternative"`) | High false positive rate | Didn't test keywords first | Use 2-3 word phrases |
| 7 | `subprocess` without `shell=True` for opencode | FileNotFoundError | opencode is a `.ps1` script | Use `shell=True` on Windows |
| 8 | Tried to pass 34KB via CLI argument | Would exceed Windows 8,191 char limit | Didn't know the limit | Pass file paths, not file contents |
| 9 | Used `--quiet` flag that doesn't exist for `opencode run` | Command printed help text and exited | Guessed at CLI flags | Always run `--help` first |
| 10 | Nested double quotes in shell command | Broke the command parsing | String interpolation with paths | Escape quotes or use single quotes |

---

# Session 2 — Fixing the M2 Extractor (2026-03-28)

> **Context:** M2 extractor was failing every time we ran `python m2_extractor.py`. The script calls OpenCode CLI via `subprocess` to analyze M1 YouTube comments and extract SaaS pain points. We went through 5+ iterations of errors before landing on a working, minimal solution.

---

## 9. Windows cp1252 Encoding vs Emoji Characters

### Problem 1: `UnicodeEncodeError` on `print()` (stdout)
The script used emoji in print statements (`📁`, `🚀`, `❌`, `✅`). On Windows, the default terminal encoding is **cp1252**, which cannot represent emoji characters. Python crashes on `print()`:
```
UnicodeEncodeError: 'charmap' codec can't encode character '\U0001f4c1' in position 0: character maps to <undefined>
```

### Fix
Force stdout/stderr to UTF-8 at the top of the script:
```python
import sys
if sys.stdout and hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if sys.stderr and hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')
```

### Problem 2: `UnicodeDecodeError` on `subprocess` stderr capture
Even after fixing stdout, `subprocess.run(..., capture_output=True, text=True)` still crashed. `capture_output=True` reads the child process's stdout/stderr using the **system default encoding** (cp1252), and OpenCode's output contains special characters (ANSI escape codes, emoji, box-drawing chars from its TUI) that can't be decoded by cp1252:
```
UnicodeDecodeError: 'charmap' codec can't decode byte 0x90 in position 407: character maps to <undefined>
```

Additionally, when the stderr capture thread crashes, `result.stderr` becomes `None`, causing a follow-up `AttributeError`:
```
AttributeError: 'NoneType' object has no attribute 'strip'
```

### The Real Fix: Don't capture output at all
Since OpenCode writes the result directly to a file (not to stdout), there's **no reason to capture its output**. Removing `capture_output=True` and `text=True` eliminates both encoding errors entirely:
```python
# ❌ Captures output → encoding crash on Windows
subprocess.run(f'opencode run "{prompt}"', shell=True, capture_output=True, text=True)

# ✅ Let opencode print directly to console — no encoding issues
subprocess.run(f'opencode run "{prompt}"', shell=True)
```

### Rules for the Future
> 1. **Only capture subprocess output if you actually need to parse it.** If the tool writes to a file, just let it print to the console.
> 2. **On Windows, `capture_output=True` + `text=True` will crash** if the child process outputs non-cp1252 characters (emoji, ANSI codes, Unicode). If you must capture, use `encoding='utf-8', errors='replace'`.
> 3. **Always guard against `None` when using `capture_output`.** If the capture thread crashes, stdout/stderr will be `None`, not an empty string.

---

## 10. OpenCode `cwd` Matters — Must Run from `C:\Users\admin`

### Problem
OpenCode was being launched with `cwd=OUTPUT_DIR` (`C:\Users\admin\OUTPUT_MS_factory`) or `cwd` set to the project workspace (`C:\Users\admin\Agentpqart1`). In both cases, OpenCode either failed to find files or couldn't resolve paths correctly.

### The Fix
OpenCode must run from the **user home directory** (`C:\Users\admin`), not from the project folder or the output folder:
```python
OPENCODE_CWD = os.path.expanduser("~")  # C:\Users\admin

subprocess.run(
    f'opencode run "{prompt}"',
    shell=True,
    cwd=OPENCODE_CWD,
)
```

### Why
OpenCode resolves relative paths from its `cwd`. When launched from `C:\Users\admin`, it can naturally resolve `OUTPUT_MS_factory\m1_raw_comments.json` as a relative path. When launched from the project dir or output dir, path resolution breaks.

### Rules for the Future
> 1. **Test CLI tools manually first** from the directory you plan to use as `cwd`. If the manual command works, use that exact directory in `subprocess`.
> 2. **Use `os.path.expanduser("~")` instead of hardcoding** `C:\Users\admin` for portability.

---

## 11. OpenCode Write-Guard: Must Read Before Overwrite

### Problem
On the first run after fixing encoding/cwd issues, OpenCode returned:
```
✗ write failed
Error: You must read file C:\Users\admin\OUTPUT_MS_factory\m2_pain_points.json before overwriting it.
Use the Read tool first
```
OpenCode has a **safety guard** — it won't overwrite an existing file unless it reads it first in the same session.

### The Fix
This resolved itself on the second run (OpenCode read the file before writing). But if the file already exists from a previous run, OpenCode may need to read it first. Using the prompt phrasing `"Create a new file at ..."` instead of `"Write to ..."` also helps.

### Rules for the Future
> 1. **Be aware of OpenCode's write-guard.** If a file already exists, OpenCode insists on reading it first before overwriting.
> 2. **Prompt phrasing matters.** "Create a new file" works better than "write to" for new output files.
> 3. **Sometimes the fix is just running it again.** The first run may fail because of OpenCode's internal state, but the second run succeeds.

---

## 12. Keep `m2_extractor.py` Minimal

### Problem
The script was bloated with ~95 lines of code doing: output capture, encoding reconfiguration, prompt escaping, JSON parsing/printing of results, detailed error handling — most of which caused more bugs than it solved.

### The Insight
**OpenCode creates the file directly.** The Python script's only job is:
1. Check M1 exists
2. Run `opencode run "..."` from the right directory
3. Check if M2 was created

That's it. ~50 lines max. Everything else was unnecessary complexity that introduced encoding bugs, quoting bugs, and None-reference crashes.

### Final Working Script
```python
subprocess.run(
    f'opencode run "{prompt}"',
    shell=True,
    cwd=os.path.expanduser("~"),
    timeout=300,
)
```
No output capture. No encoding hacks. No prompt escaping. Just launch the command and check if the file exists afterward.

### Rules for the Future
> 1. **If a CLI tool writes its output to a file, don't capture stdout.** Just check if the file exists afterward.
> 2. **Every line of "just in case" code is a potential bug.** Only add complexity when you have a specific reason.
> 3. **Match the script's complexity to its actual job.** If it's a thin wrapper around a CLI tool, keep it thin.

---

## Updated Mistakes Table (Session 2)

| # | Mistake | Impact | Root Cause | Fix |
|---|---|---|---|---|
| 11 | Emoji in `print()` on Windows cp1252 terminal | `UnicodeEncodeError` crash | cp1252 can't encode emoji | `sys.stdout.reconfigure(encoding='utf-8')` or just don't use emoji |
| 12 | `capture_output=True` with OpenCode's ANSI/emoji output | `UnicodeDecodeError` crash + `None` stderr | cp1252 can't decode OpenCode's TUI output | Don't capture output — let it print to console |
| 13 | `cwd` set to project dir or output dir | OpenCode couldn't resolve paths | Wrong working directory for OpenCode | Use `os.path.expanduser("~")` as cwd |
| 14 | Trying to overwrite existing M2 file | OpenCode's write-guard refused | OpenCode requires read-before-overwrite | Run again, or delete old file first |
| 15 | Over-engineered m2_extractor.py (~95 lines) | More code = more bugs (encoding, None refs, quoting) | Defensive coding without clear need | Strip to ~50 lines — just launch the command |
