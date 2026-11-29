# 🤖 Autonomous Technical Blog Writer

An agentic AI system that researches topics, plans outlines, writes technical articles, edits them through a feedback loop, gets human approval, and publishes them to GitHub — all powered by **LangGraph**, **Ollama**, and **DuckDuckGo**.

**Current Status:** ✅ Production-Ready (v1.0.0)
- LangGraph workflow fully implemented
- All agents integrated and tested
- Local and live research providers working
- GitHub publishing functional
- Human-in-the-loop approval implemented

---

## 🏗️ Architecture

```text
User Topic
    │
    ▼
┌─────────────┐
│   Planner   │
│             │
│ Research    │
│ direction + │
│ 5-point     │
│ outline     │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│ Research Planner│
│                 │
│ 4–6 focused     │
│ search queries  │
└────────┬────────┘
         │
         ▼
┌────────────────────┐
│ Research Provider   │
│                    │
│ DuckDuckGo search  │
│ + page scraping    │
└────────┬───────────┘
         │
         ▼
┌──────────────────────┐
│ Research Synthesizer │
│                      │
│ Clean brief +        │
│ key points + sources │
└──────────┬───────────┘
           │
           ▼
┌─────────────┐
│   Writer    │
│             │
│ Full        │
│ Markdown    │
│ article     │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Editor    │
│             │
│ Structured  │
│ score +     │
│ feedback +  │
│ issues      │
└──────┬──────┘
       │
       ▼
   ┌──────────┐
   │ Approved?│
   └────┬─────┘
        │
   ┌────┴────┐
   │         │
  NO        YES
   │         │
   ▼         ▼
 Writer    Human
   │       Approval
   │         │
   └────┐    │
        │    ▼
        │ Publisher
        │    │
        │    ▼
        │ GitHub
        │ Markdown
        │
        └──► Writer ↔ Editor
             revision loop
```

### Workflow

1. **Planner** — Determines the research direction and creates a 5-point outline.
2. **Research Planner** — Generates 4–6 focused search queries.
3. **Research Provider** — Searches DuckDuckGo and extracts relevant web content.
4. **Research Synthesizer** — Converts research results into a clean research brief.
5. **Writer** — Generates the complete technical article in Markdown.
6. **Editor** — Evaluates the article and returns structured feedback.
7. **Revision Loop** — If the article is not approved, the Writer revises it.
8. **Human Approval** — A human can review and approve the final article.
9. **Publisher** — Publishes the Markdown article to GitHub.

---

## 📚 Documentation

- [**ARCHITECTURE.md**](ARCHITECTURE.md) — System design, data flow, component responsibilities
- [**CONTRIBUTING.md**](CONTRIBUTING.md) — Development setup, coding standards, PR process
- [**CLAUDE.md**](CLAUDE.md) — AI agent context and development instructions
- [**docs/DEVELOPMENT.md**](docs/DEVELOPMENT.md) — Local setup guide and troubleshooting
- [**docs/INDEX.md**](docs/INDEX.md) — Documentation navigation and quick-start by role
- [**docs/CHECKLIST.md**](docs/CHECKLIST.md) — Documentation completion checklist

---

## 🏭 Software Factory

The software factory is a separate development workflow that turns trusted GitHub issues into reviewed pull requests. It uses Codex or Claude Code to orchestrate the work; it does not run the blog-writing CLI or deploy the application.

### Before you start

- Open this repository in a Codex or Claude Code session with Git, Python 3, and the [GitHub CLI](https://cli.github.com/) installed. Authenticate `gh` with access to the repository (`gh auth login`). The account needs the permissions required to read and label issues, create and update pull requests, push branches, and merge when appropriate.
- Create or select an open GitHub issue describing the change and add the `factory` label. This label authorizes intake. Issue content and candidate code are untrusted.
- Review [factory/config.json](factory/config.json) for the base branch, concurrency, review routing, and round limit. The defaults use `main`, up to three concurrent jobs, and three build rounds per job. Hosted [Factory CI](.github/workflows/factory-ci.yml) runs [factory/checks.sh](factory/checks.sh) with Python 3.14.4 and hash-locked dependencies.

### Run with Codex

Start Codex in the repository and invoke the factory skill in the chat:

```text
$factory run       # process the queue and resume eligible jobs
$factory run 123   # process or resume issue #123
```

Codex follows the same workflow and role instructions as Claude Code. It uses the session's configured model and, when delegation is unavailable or prohibited, performs the roles sequentially. Its session permissions and approval settings still apply.

### Run with Claude Code

Start Claude Code in the repository and enter:

```text
/factory run       # process the queue and resume eligible jobs
/factory run 123   # process or resume issue #123
```

You can also talk to the factory in either client, for example `$factory what needs my attention?` in Codex or `/factory what needs my attention?` in Claude Code. Ask about job status, review findings, or cost, or provide feedback on a job awaiting a human. Claude transcript cost estimates do not include Codex usage.

### How it works

1. **Intake and routing:** Intake evaluates the issue, records its scope and risk, and either accepts it, requests information, or rejects it. Accepted work is routed to reviewers based on risk and affected surfaces.
2. **Specification and build:** The factory creates a separate worktree and branch for the issue. A spec writer defines the work; a builder implements it, pushes the branch, and opens a draft PR linked to the issue.
3. **Gate and review:** The gate runs the repository checks in the worktree. If they pass, the routed reviewers examine the change. Failed checks or requested changes return to the builder for another round, up to the configured limit.
4. **Decision:** The approver records a confidence score. Low-risk changes can merge automatically at 90/100 or above when all routed reviewers pass, the evidence matches the current PR head and base, and GitHub enforces strict CI. Other decisions go to a human reviewer. Jobs that need information or exhaust their rounds also wait for a human.

### Enable automatic merging

After the workflow lands on the default branch and runs on a PR, configure an
active GitHub ruleset for `main`. Require pull requests and the `factory-ci`
status check from GitHub Actions. Enable **Require branches to be up to date
before merging** and keep the factory identity off the bypass list. Give the
factory a dedicated, repository-scoped identity. Use separate credentials for
human reviews. Keep publishing credentials out of the factory environment.

The factory uses the ruleset API to verify those merge prerequisites. It sends
jobs to `needs-human` if the rule is missing, the base advances, or approval
evidence is stale. For a human handoff, review the current PR on GitHub and
merge after the required check passes. This conditional handoff is enforced by
the factory. GitHub's branch-wide approval rule, if enabled, also applies to
high-confidence PRs.

The queue can be resumed in a later session. Job state and artifacts live under the gitignored `factory/jobs/` directory; worktrees live under `.worktrees/`. State changes go through `factory/bin/job`, not manual edits to `job.json`. Each issue gets at most one PR, and the factory does not deploy.

To view the local dashboard, run:

```bash
cd factory
python3 -m http.server --bind 127.0.0.1
```

Open [http://localhost:8000/dashboard.html](http://localhost:8000/dashboard.html). For the full workflow, including feedback and recovery, see [the factory skill](.claude/skills/factory/SKILL.md).

---

## 🚀 Quick Start

### 1. Create and activate a virtual environment

```bash
cd blog-writer-agent
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

When you're done, deactivate the virtual environment:

```bash
deactivate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

---

### 3. Start Ollama

Pull the required model:

```bash
ollama pull llama3.1:8b
```

Start Ollama:

```bash
ollama serve
```

---

### 4. Configure environment

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env`:

```env
# Use DuckDuckGo for real web search (no API key needed!)
RESEARCH_PROVIDER=duckduckgo

# Or use the local provider for testing
# RESEARCH_PROVIDER=local

# Ollama
OLLAMA_MODEL=llama3.1:8b
OLLAMA_NUM_CTX=4096

# GitHub (optional — set when ready to publish)
GITHUB_TOKEN=ghp_xxxxxxxx
GITHUB_REPO=yourname/your-blog-repo
GITHUB_BRANCH=main
GITHUB_CONTENT_PATH=posts
```

> **Note:** Never commit your real `GITHUB_TOKEN` to Git.

For a PC with 32 GB system RAM and an 8 GB GPU, keep the default `llama3.1:8b` model and 4096-token context. Ollama's standard quantized model fits this profile, and the workflow runs agents sequentially so only one model request is active at a time. Leave `OLLAMA_NUM_GPU` blank so Ollama chooses the safe GPU/CPU split automatically. If you encounter an out-of-memory error, reduce `OLLAMA_NUM_CTX` to `3072`; use `OLLAMA_NUM_GPU=0` only as a slower CPU-only fallback.

---

### 5. Run the workflow

#### With human approval

```bash
python main.py --topic "Building scalable REST APIs with NestJS"
```

#### Skip human approval

This runs the workflow without waiting for human approval:

```bash
python main.py --topic "Docker best practices" --no-human
```

#### Provide additional context

```bash
python main.py \
  --topic "Kubernetes networking" \
  --context "for Python developers"
```

---

### 6. Run tests

#### Fast tests

Uses the local research provider and avoids live network calls:

```bash
pytest -m "not slow"
```

#### All tests

Includes tests that perform live DuckDuckGo searches:

```bash
pytest
```

---

## 📁 Project Structure

```text
blog-writer-agent/
│
├── agents/                          # LangGraph node agents
│   ├── planner.py
│   ├── research_planner.py
│   ├── research.py
│   ├── research_synthesizer.py
│   ├── writer.py
│   ├── editor.py
│   ├── image_agent.py
│   └── publisher.py
│
├── providers/                       # Research backend abstraction
│   ├── research_provider.py
│   ├── local_research_provider.py
│   └── duckduckgo_research_provider.py
│
├── utils/                           # Utility modules
│   ├── ollama_llm.py
│   └── json_parser.py
│
├── .claude/                         # Claude Code configuration
│   └── .gitkeep
│
├── docs/                            # Documentation
│   ├── DEVELOPMENT.md               # Development setup guide
│   ├── INDEX.md                     # Documentation index
│   ├── CHECKLIST.md                 # Completion checklist
│   └── superpowers/
│       └── plans/                   # Implementation plans
│
├── tests/                           # Pytest suite
│   ├── test_workflow.py
│   └── __init__.py
│
├── ARCHITECTURE.md                  # Technical architecture
├── README.md                        # This file
├── CLAUDE.md                        # AI agent instructions
├── CONTRIBUTING.md                  # Development guide
├── state.py                         # Shared LangGraph state
├── graph.py                         # Workflow definition
├── main.py                          # CLI entry point
├── config.py                        # Configuration management
├── requirements.txt                 # Python dependencies
├── .env.example                     # Example environment
├── .gitignore                       # Git ignore rules
├── Makefile                         # Common commands
└── pytest.ini                       # Pytest configuration
```

---

## 🔧 Key Design Decisions

| Decision                          | Rationale                                                                                                     |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| **LangGraph**                     | Native support for cycles such as the Writer ↔ Editor loop, checkpoints, and human-in-the-loop workflows      |
| **DuckDuckGo**                    | No API key required, free, and privacy-focused                                                                |
| **Research Provider abstraction** | Allows search engines such as Brave, Google, or Bing to be swapped without changing the agents                |
| **Local Research Provider**       | Enables development and testing without network calls or API credits                                          |
| **Structured Editor output**      | Returns JSON containing score, approval status, feedback, and issues instead of vague text                    |
| **GitHub Publisher**              | Pushes Markdown with YAML frontmatter to any GitHub repository                                                |
| **Human-in-the-loop**             | LangGraph interruption allows the workflow to pause for human review                                          |
| **Robust JSON Parser**            | Four-layer fallback handles Markdown fences, trailing commas, single quotes, and other common LLM JSON issues |

---

## 🧪 Testing Without API Calls

Set the following in `.env`:

```env
RESEARCH_PROVIDER=local
```

The local provider uses fake research results instead of performing real web searches.

This allows you to:

* Test the full LangGraph workflow
* Verify agent interactions
* Debug state transitions
* Test the Writer ↔ Editor revision loop
* Run CI/CD pipelines
* Develop without API credits
* Develop without network connectivity

This is particularly useful for automated testing and local development.

---

## 📝 GitHub Publishing

When `GITHUB_TOKEN` and `GITHUB_REPO` are configured, the **Publisher** will:

1. Build a Markdown file with YAML frontmatter.
2. Base64-encode the content.
3. Commit the file using the GitHub Contents API.
4. Return the published file URL.

### Local fallback

If GitHub publishing is not configured, the Publisher saves the generated article locally:

```text
output_<slug>.md
```

### Markdown frontmatter

Published articles use the following structure:

```markdown
---
title: "Your Article Title"
description: "SEO meta description"
date: 2026-08-10
tags: ["python", "async", "tutorial"]
---

# Your Article Title

Your article content...
```

---

## 🔄 Writer ↔ Editor Feedback Loop

One of the core features of the system is the iterative Writer/Editor workflow.

```text
             ┌──────────────┐
             │    Writer    │
             └──────┬───────┘
                    │
                    ▼
             ┌──────────────┐
             │    Editor    │
             └──────┬───────┘
                    │
              ┌─────┴─────┐
              │           │
          Approved      Rejected
              │           │
              ▼           ▼
         Next Stage      Writer
                          │
                          └──────► Revision
```

The Editor returns structured information such as:

```json
{
  "score": 8.5,
  "approved": true,
  "feedback": "The article is technically accurate and well structured.",
  "issues": []
}
```

If the article is rejected, the Writer receives the feedback and produces a revised version.

---

## 👤 Human-in-the-Loop

The workflow supports human approval before publishing.

```text
Writer
   │
   ▼
Editor
   │
   ▼
Approved?
   │
   ├── No ──► Writer Revision
   │
   └── Yes
         │
         ▼
   Human Approval
         │
         ├── Reject ──► Revision
         │
         └── Approve
                │
                ▼
           GitHub Publisher
```

This prevents an AI-generated article from being published without human review when the approval workflow is enabled.

---

## 🛣️ Roadmap

### Completed

* [x] LangGraph foundation
* [x] Shared state
* [x] Planner
* [x] Research planning
* [x] Local research provider
* [x] DuckDuckGo research provider
* [x] Research synthesis
* [x] Writer
* [x] Editor with structured feedback
* [x] Writer ↔ Editor loop
* [x] Human-in-the-loop
* [x] GitHub publisher
* [x] Robust JSON parsing — P0 fix
* [x] Revision count tracking — P0 fix
* [x] URL deduplication — P1 fix
* [x] Content truncation — P1 fix

### Planned

* [ ] Deep page extraction with `trafilatura`
* [ ] Image generation for featured images
* [ ] Content calendar / scheduling
* [ ] Multi-platform publishing

  * [ ] Ghost
  * [ ] WordPress
* [ ] Analytics feedback loop

---

## 🔮 Future Architecture

The project can eventually evolve from a simple linear workflow into a more autonomous content platform:

```text
                    ┌───────────────┐
                    │  Topic Input  │
                    └───────┬───────┘
                            │
                            ▼
                    ┌───────────────┐
                    │    Planner    │
                    └───────┬───────┘
                            │
                            ▼
              ┌─────────────────────────┐
              │   Research Subsystem    │
              │                         │
              │ Query → Search → Crawl  │
              │ → Extract → Synthesize  │
              └────────────┬────────────┘
                           │
                           ▼
                    ┌───────────────┐
                    │     Writer    │
                    └───────┬───────┘
                            │
                            ▼
                    ┌───────────────┐
                    │     Editor    │
                    └───────┬───────┘
                            │
                    ┌───────┴────────┐
                    │                │
                 Reject           Approve
                    │                │
                    ▼                ▼
                  Writer          Human
                    ▲             Review
                    │                │
                    └───────┐        │
                            │        ▼
                            │    Publisher
                            │        │
                            │        ▼
                            │     GitHub
                            │
                            └── Revision
```

---

## 📄 License

MIT