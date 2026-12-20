# Claude Platform 101: Learning Log

This repo holds my working notes and practice scripts from Anthropic's **Claude Platform 101** course. Each file is a small, self-contained experiment with one feature of the Claude API. I start with a plain "Hello" call and work up to agent loops, server-side tools, extended thinking, Skills and Managed Agents.

The scripts are for learning, not production. Tool results are hardcoded or random, and some files repeat the same exercise in another language so I can compare the Python and TypeScript SDKs.

---

## Setup

**API key.** Put your key in `.env.local` in the repo root. Git ignores this file.

```
ANTHROPIC_API_KEY=sk-ant-...
```

**Python** (3.10+):

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows; use `source .venv/bin/activate` on macOS/Linux
pip install -r requirements.txt
python agent.py
```

**Node / TypeScript** (Node 20+). Dependencies are in `package.json`: `@anthropic-ai/sdk` and `zod`.

```bash
npm install
node agent2.mjs
npx tsx agent2better.mts         # .mts files need a TS runner such as tsx
```

The JS/TS scripts don't load `.env.local`. Set `ANTHROPIC_API_KEY` in your shell before running them, or run them with `node --env-file=.env.local`.

---

## Log

### 1. First contact: the Messages API (Dec 18)

| File | What it does |
|---|---|
| [first.py](first.py) | Sends "Hello" to Claude and prints the reply. Covers the client, `messages.create`, `model`, `max_tokens` and `content[0].text`. |
| [first.js](first.js) | The same call with the TypeScript SDK. |
| [review.mts](review.mts) | Adds a **system prompt** ("You are a terse senior code reviewer"). Claude reviews a deliberately buggy `add()` function that subtracts. |

**Takeaways**
- A response's `content` is a list of **blocks**, not a single string. Iterate over it and filter by `block.type === "text"`.
- The system prompt sets the persona and output format separately from the user's message.

### 2. Tool use and the agent loop (Dec 18)

| File | What it does |
|---|---|
| [agent.py](agent.py) | A hand-written agent loop with one `get_weather` tool. Asks "What should I wear in Austin today?" |
| [agent2.mjs](agent2.mjs) | The same loop in JavaScript with **two** tools (`get_weather`, `get_forecast`). Claude decides to call both for a Denver trip. |
| [agent2better.mts](agent2better.mts) | The same Denver example with the SDK's **tool runner** and **Zod** schemas (`betaZodTool`). The SDK runs the loop. |

**Takeaways**
- You define a tool with a name, a description and a JSON Schema for its input. Claude never runs your code: it asks you to run it.
- The loop works like this:
  1. Call the API.
  2. If `stop_reason == "tool_use"`, run each `tool_use` block.
  3. Append the assistant turn, then a user turn of `tool_result` blocks, each matched by `tool_use_id`.
  4. Repeat until `end_turn`.
- Handle every other stop reason (`max_tokens`, `refusal`) by breaking out of the loop. Looping again would resend, and pay for, the same request.
- Claude can ask for several tools in one turn. Return all their results together in the next user message.
- `toolRunner` and Zod remove the boilerplate: schemas are typed, and `run` functions are called for you.

### 3. Extended thinking and effort (Dec 18–19)

| File | What it does |
|---|---|
| [road_trip.py](road_trip.py) | Plans a two-stop road trip out of San Francisco, weighing (random) weather against drive time. Uses `thinking={"type": "adaptive", "display": "summarized"}` and `output_config={"effort": "high"}`. |

**Takeaways**
- With adaptive thinking, the model decides how much to reason. `display: "summarized"` returns a summary of that reasoning as `thinking` blocks.
- `effort` (`low` → `max`) trades speed and cost against thoroughness.
- When you use thinking together with tools, send the assistant's content back **unchanged**, thinking blocks included.

### 4. Server-side tools (Dec 19)

| File | What it does |
|---|---|
| [tools.py](tools.py) | Two calls. **Web search** finds Anthropic's latest model release. **Code execution** computes the mean and standard deviation of 1–10 in a sandbox. |

**Takeaways**
- Server tools are declared by `type` (for example `web_search_20260209`). Anthropic runs them, so you don't write an agent loop.
- The response contains `server_tool_use` blocks and tool-specific result blocks (for example `bash_code_execution_tool_result` with `stdout`) alongside the text.

### 5. Agent Skills (Dec 19)

| File | What it does |
|---|---|
| [status-report-skill/SKILL.md](status-report-skill/SKILL.md) | A custom Skill that turns an activity log into a status report with Done, Blockers and Summary sections. |
| [status_report.py](status_report.py) | Uploads the skill once with `client.skills.create(files=files_from_dir(...))` (now commented out). Then calls it through `container={"skills": [...]}` with the code-execution tool enabled. |

**Takeaways**
- A Skill is a folder with a `SKILL.md`. Its YAML front matter (`name`, `description`) tells Claude when to use it, and the body holds the instructions.
- You upload a skill once, then refer to it by `skill_id` and `version`.
- Skills run inside a container, so the code-execution tool has to be enabled.

### 6. Managed Agents (Dec 19)

| File | What it does |
|---|---|
| [managedAgent.py](managedAgent.py) | Creates a hosted **agent** with the built-in agent toolset, a cloud **environment** with limited networking, and a **session**. It sends a task ("create a file, count its lines") and streams events until the session is idle. |

**Takeaways**
- Managed Agents move the loop and the sandbox to Anthropic's side: agent → environment → session → events.
- Open the event stream **before** you send the kickoff message, so you don't miss early events.
- Handle the event types: `agent.message` (text), `agent.tool_use` (tool calls) and `session.status_idle` (done).

---

## Open items / things to tidy

- Code-execution tool versions differ: `code_execution_20260120` in `tools.py` and `code_execution_20250825` in `status_report.py`.
