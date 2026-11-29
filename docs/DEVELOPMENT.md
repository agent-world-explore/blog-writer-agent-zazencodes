# Local Development Setup

This guide walks through setting up a complete development environment for the Autonomous Technical Blog Writer.

## System Requirements

- macOS, Linux, or Windows (WSL2)
- Python 3.9 or newer
- Ollama (for local LLM inference)
- 16+ GB RAM; 32 GB recommended for comfortable local development
- 8 GB VRAM recommended for GPU-accelerated `llama3.1:8b` inference
- Internet connection (for initial downloads)

## Step 1: Clone the Repository

```bash
git clone <repository-url>
cd blog-writer-agent
```

## Step 2: Install Python Dependencies

Create an isolated virtual environment so project dependencies do not conflict with other Python projects on your machine:

```bash
python -m venv .venv
source .venv/bin/activate   # on Windows (WSL2): source .venv/bin/activate
```

Upgrade `pip` and install the project's dependencies from `requirements.txt`:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Expected output:** pip will resolve and install `langgraph`, `langchain`, `langchain-ollama`, `pydantic`, `python-dotenv`, `ddgs`, `beautifulsoup4`, `lxml`, `httpx`, `trafilatura`, `Pillow`, `pytest`, `pytest-asyncio`, and `tenacity`. The install should finish with a line similar to:

```
Successfully installed langgraph-... langchain-... pytest-... ...
```

If you prefer, you can use the provided `Makefile` shortcut instead of the two commands above:

```bash
make setup
```

## Step 3: Set Up Ollama

The workflow uses [Ollama](https://ollama.ai) to run the `llama3.1:8b` model locally, so no external LLM API key is required.

1. Install Ollama by following the instructions at [https://ollama.ai](https://ollama.ai) for your platform.
2. Pull the model used by this project:

   ```bash
   ollama pull llama3.1:8b
   ```

   > **Size warning:** the `llama3.1:8b` model is approximately 4-5 GB. Make sure you have enough disk space and a stable internet connection before starting the download.

3. Start the Ollama server (if it is not already running as a background service):

   ```bash
   ollama serve
   ```

4. Verify Ollama is up and responding:

   ```bash
   curl http://localhost:11434/api/tags
   ```

   You should see a JSON response listing `llama3.1:8b` among the installed models. If the command hangs or returns a connection error, Ollama is not running — see the [Troubleshooting](#troubleshooting) section below.

## Step 4: Configure Environment

Copy the example environment file and adjust it for local development:

```bash
cp .env.example .env
```

For local development without any external services, edit `.env` so it looks like this:

```bash
# ── Ollama ─────────────────────────────────────────────
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
OLLAMA_TEMPERATURE=0.7
OLLAMA_NUM_CTX=4096
OLLAMA_NUM_GPU=
OLLAMA_KEEP_ALIVE=5m

# ── Research ───────────────────────────────────────────
MAX_SEARCH_RESULTS=5
MAX_CONTENT_LENGTH=6000
MAX_RESEARCH_CONTEXT_CHARS=12000
RESEARCH_PROVIDER=local

# ── Editor ─────────────────────────────────────────────
MAX_REVISIONS=3
MIN_EDITOR_SCORE=7

# ── GitHub Publisher (optional — leave empty for local dev) ──
GITHUB_TOKEN=
GITHUB_REPO=
GITHUB_BRANCH=main
GITHUB_CONTENT_PATH=content/posts
GITHUB_AUTHOR_NAME=Blog Bot
GITHUB_AUTHOR_EMAIL=bot@example.com

# ── Workflow ───────────────────────────────────────────
HUMAN_IN_THE_LOOP=true
```

`RESEARCH_PROVIDER=local` avoids making live network calls to DuckDuckGo during development and testing, which keeps the workflow fast, deterministic, and usable offline. Switch it to `duckduckgo` once you want real web research.

## Step 5: Verify Your Setup

Run the fast test suite (network-dependent tests marked `@pytest.mark.slow` are skipped):

```bash
pytest -m "not slow"
```

**Expected output:** all collected tests should pass, ending with a summary line similar to:

```
================= N passed in X.XXs =================
```

Once tests pass, do a quick end-to-end run of the workflow with human approval disabled so it completes without waiting on input:

```bash
python main.py --topic "Docker best practices" --no-human --no-image
```

You should see console output moving through the workflow phases (`PHASE 1: AI WORKFLOW`, `PHASE 2: HUMAN REVIEW`, `PHASE 4: PUBLISHING`) and finishing with a `WORKFLOW COMPLETE` summary.

## Optional — GitHub Publishing Setup

Publishing the generated article to a GitHub repository is optional. Local development and testing work fully without it.

1. Create a GitHub Personal Access Token (classic or fine-grained) with `repo` (or `contents: write`) permissions:
   - Go to GitHub → **Settings** → **Developer settings** → **Personal access tokens**.
   - Generate a new token and copy it — you will not be able to view it again.
2. Add the token and target repository to your `.env` file:

   ```bash
   GITHUB_TOKEN=ghp_your_token_here
   GITHUB_REPO=yourusername/your-blog-repo
   GITHUB_BRANCH=main
   GITHUB_CONTENT_PATH=content/posts
   GITHUB_AUTHOR_NAME=Blog Bot
   GITHUB_AUTHOR_EMAIL=bot@example.com
   ```

3. Verify the token works before running the full workflow:

   ```bash
   curl -H "Authorization: token $GITHUB_TOKEN" https://api.github.com/repos/yourusername/your-blog-repo
   ```

   A successful response returns repository metadata as JSON. A `401` or `404` means the token or repository name is incorrect.

## Common Development Tasks

### Running the full workflow

With human-in-the-loop approval (default):

```bash
python main.py --topic "Building scalable REST APIs with NestJS"
```

You will be prompted with `Approve for publishing? [y/n]:` after the editor approves the draft.

Without human approval (auto-publish, useful for scripting and local iteration):

```bash
python main.py --topic "Building scalable REST APIs with NestJS" --no-human
```

Additional flags:

```bash
python main.py --topic "Kubernetes networking" --context "for backend developers" --no-human --no-image
```

### Running tests

Run only fast tests (recommended for everyday development):

```bash
pytest -m "not slow"
```

Run the entire test suite, including slow/network-dependent tests:

```bash
pytest
```

Run a specific test file or test:

```bash
pytest tests/test_workflow.py
pytest tests/test_workflow.py::test_specific_case
```

Run with verbose output for debugging test failures:

```bash
pytest -v -m "not slow"
```

### Making code changes

- Agent logic lives under `agents/` (one file per agent, e.g. `planner.py`, `researcher.py`, `writer.py`, `editor.py`, `publisher.py`, `image_agent.py`).
- Shared workflow state is defined in `state.py`; the LangGraph workflow is wired up in `graph.py`.
- Configuration defaults live in `config.py` and are overridden via `.env`.
- After changing agent behavior, re-run `pytest -m "not slow"` and do a manual `--no-human` run to confirm the workflow still completes end to end.

### Debugging

- Add `print()` statements or use `import pdb; pdb.set_trace()` inside an agent function to inspect state mid-workflow.
- Use `--thread-id <id>` with `main.py` to resume/inspect a specific LangGraph checkpointed thread.
- Set `OLLAMA_TEMPERATURE` lower (e.g. `0.2`) in `.env` for more deterministic output while debugging prompt issues.
- Increase logging by running Ollama in the foreground (`ollama serve`) in a separate terminal to see raw request/response activity.

## Troubleshooting

### "Connection refused" when running workflow

**Problem:** `main.py` (or a test) fails with a connection error such as `httpx.ConnectError: [Errno 61] Connection refused` when talking to Ollama.

**Solution:** Ollama is not running. Start it with `ollama serve` in a separate terminal, then verify it responds with `curl http://localhost:11434/api/tags`. Also confirm `OLLAMA_BASE_URL` in `.env` matches the address Ollama is actually listening on.

### "Model not found" error

**Problem:** Ollama returns an error like `model "llama3.1:8b" not found` when the workflow tries to generate content.

**Solution:** Pull the model before running the workflow: `ollama pull llama3.1:8b`. Confirm it is installed with `ollama list`, and make sure `OLLAMA_MODEL` in `.env` exactly matches the model name shown there.

### Tests fail with import errors

**Problem:** Running `pytest` fails immediately with `ModuleNotFoundError` for a project or third-party module.

**Solution:** Make sure your virtual environment is activated (`source .venv/bin/activate`) and dependencies are installed (`pip install -r requirements.txt`). If a third-party import is missing, re-run the install command — `requirements.txt` may have changed since your virtual environment was created.

### Running from wrong directory

**Problem:** `python main.py ...` or `pytest` fails with `FileNotFoundError` or cannot find `.env` / project modules.

**Solution:** Always run commands from the repository root (`blog-writer-agent/`), not from inside `agents/`, `tests/`, or another subdirectory. Confirm with `pwd` and `ls` that you see `main.py`, `config.py`, and `.env` in the current directory.

### Workflow gets stuck at "Human Review"

**Problem:** The workflow prints `PHASE 2: HUMAN REVIEW` and then appears to hang.

**Solution:** This is expected — the workflow is waiting for keyboard input at the `Approve for publishing? [y/n]:` prompt. Type `y` or `n` and press Enter. If you are running the workflow non-interactively (e.g. in a script or CI), pass `--no-human` to skip the prompt entirely.

## Next Steps

- Read [CONTRIBUTING.md](../CONTRIBUTING.md) for the contribution workflow, coding conventions, and pull request process.
- Read [ARCHITECTURE.md](../ARCHITECTURE.md) to understand how the LangGraph workflow, agents, and providers fit together.
- Read [CLAUDE.md](../CLAUDE.md) for guidance on working with AI coding assistants in this codebase.
- Explore the agents under `agents/` and try running the workflow with different topics, flags, and `RESEARCH_PROVIDER` settings to see how behavior changes.

## Getting Help

- **Setup issues:** re-check the steps above, especially Ollama installation and `.env` configuration, and see the Troubleshooting section.
- **Development questions:** see [CONTRIBUTING.md](../CONTRIBUTING.md) for coding standards and how to propose changes.
- **Architecture questions:** see [ARCHITECTURE.md](../ARCHITECTURE.md) for how the workflow, state, and agents are structured.
- **AI-assisted development:** see [CLAUDE.md](../CLAUDE.md) for conventions to follow when using AI coding assistants on this project.
