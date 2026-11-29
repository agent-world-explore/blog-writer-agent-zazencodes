# Contributing

Thank you for your interest in contributing to the Autonomous Technical Blog Writer! This guide will help you set up a development environment and submit contributions.

## Development Setup

### Prerequisites

- Python 3.9+
- Ollama running locally with llama3.1:8b (or your chosen model)
- Git

### 1. Clone the repository

```bash
git clone <repository-url>
cd blog-writer-agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

```bash
cp .env.example .env
# Edit .env with your settings (see ARCHITECTURE.md > Configuration)
```

### 5. Verify Ollama is running

```bash
ollama serve
# In another terminal:
ollama pull llama3.1:8b
```

### 6. Run tests to verify setup

```bash
pytest -m "not slow"
```

Expected output: All tests pass, no network calls.

## Development Workflow

### 1. Create a feature branch

Branch names should be prefixed by the kind of change they contain:

```bash
git checkout -b feature/add-medium-publisher
git checkout -b fix/revision-count-off-by-one
```

### 2. Make your changes

Keep commits atomic — one logical change per commit. Prefer several small,
reviewable commits over one large commit that mixes unrelated changes.

### 3. Write or update tests

New behavior needs a test. Use the `LocalResearchProvider`
(`providers/local_research_provider.py`) instead of the real DuckDuckGo
provider so tests run offline and deterministically — see
`tests/test_workflow.py::TestLocalResearchProvider` for the pattern:

```python
from providers.local_research_provider import LocalResearchProvider


def test_search_returns_results():
    provider = LocalResearchProvider()
    results = provider.search(["python async", "fastapi tutorial"])

    assert len(results) == 2
    assert all(r.title for r in results)
```

### 4. Check code style

Follow the conventions already used across `agents/`, `providers/`, and
`utils/`:

- Type hints on all function signatures (parameters and return types)
- Google-style docstrings (one-line summary, `Args:`/`Returns:` when the
  signature isn't self-explanatory)
- Keep functions focused; extract a helper if a node function grows past
  roughly 60-80 lines
- No commented-out code — delete it (git history keeps the record)

Example of the expected style, based on `providers/local_research_provider.py`:

```python
from typing import List
from providers.research_provider import ResearchProvider, ResearchResult


class ExampleProvider(ResearchProvider):
    """Short description of what this provider does."""

    def search(self, queries: List[str]) -> List[ResearchResult]:
        """Execute research queries and return normalized results.

        Args:
            queries: Search queries to run.

        Returns:
            A list of normalized ResearchResult objects.
        """
        return []
```

## Testing

Tests live under `tests/` and run with `pytest`. `tests/test_workflow.py`
covers the JSON parser, research providers, research synthesis, editor
routing logic, and state schema.

### Running tests

```bash
# Fast tests only (no network calls) — use this during normal development
pytest -m "not slow"

# All tests, including slow/network tests
pytest

# A single test file
pytest tests/test_workflow.py

# A single test, with print output shown
pytest tests/test_workflow.py::TestEditorRouting::test_approved_routes_forward -s
```

### Markers

Tests that require network access (e.g. live DuckDuckGo calls) are marked
`@pytest.mark.slow`, as configured in `pytest.ini`:

```python
@pytest.mark.slow
def test_search_live(self):
    provider = DuckDuckGoResearchProvider(max_results=2)
    results = provider.search(["python asyncio best practices"])
    assert len(results) > 0
```

Run `pytest -m "not slow"` to skip these during day-to-day development, and
the full `pytest` suite (or specifically `pytest -m slow`) before opening a
PR that touches a provider or anything network-related.

### Writing tests with the local research provider

Any test that exercises research or synthesis logic should use
`LocalResearchProvider` rather than a live provider, so it stays fast and
offline:

```python
from providers.local_research_provider import LocalResearchProvider
from agents.research_synthesizer import synthesize


def test_synthesize_produces_key_points():
    provider = LocalResearchProvider()
    results = provider.search(["test query"])
    output = synthesize(results)

    assert "research" in output
    assert "research_key_points" in output
    assert "research_sources" in output
```

## Submitting Changes

### Commit message format

Use a short type prefix followed by a concise, imperative summary:

```
feat: add Medium publisher provider
fix: correct off-by-one in revision count
docs: update ARCHITECTURE.md with new agent
test: add coverage for research synthesizer deduplication
refactor: extract meta description generation from writer
```

Common types: `feat`, `fix`, `docs`, `test`, `refactor`.

### Push and open a PR

```bash
git push -u origin feature/add-medium-publisher
```

Then open a pull request against `main` with a description of what changed
and why.

### PR checklist

Before requesting review, confirm:

- [ ] Code has been tested manually (or via `pytest`) end to end
- [ ] `pytest -m "not slow"` passes locally
- [ ] No debug code (stray `print`/`breakpoint()` calls, commented-out code)
- [ ] New/changed functions have type hints
- [ ] Relevant docs updated (`README.md`, `ARCHITECTURE.md`, `.env.example`)
- [ ] Commits are atomic with clear messages
- [ ] No secrets, tokens, or credentials committed (check `.env` is not staged)

### Code review expectations

Reviewers will check that changes respect the state machine (see
Architecture & Design Guidelines below), that new agents/providers follow
existing patterns, and that tests cover the new behavior. Expect at least
one round of feedback on non-trivial changes — please respond to comments
rather than force-pushing over them.

## Architecture & Design Guidelines

Keep these five principles in mind for any change:

1. **Respect the state machine** — data flows through `BlogState`
   (`state.py`). Nodes read what they need from state and return a dict of
   the fields they update; they should not reach into other nodes directly.
2. **Keep agents focused** — each agent in `agents/` has one responsibility
   (plan, research, write, edit, publish). If a node starts doing two
   unrelated things, split it into two nodes.
3. **Use provider abstraction** — never call an external API (LLM, search
   engine, etc.) directly from an agent. Go through `utils/ollama_llm.py`
   for the LLM and through a `ResearchProvider` subclass for research.
4. **Error accumulation** — don't raise and crash the workflow for
   recoverable issues; append a message to `state["errors"]` (an
   `Annotated[List[str], operator.add]` field, so appended values merge
   automatically across nodes).
5. **Configuration over code** — anything that could plausibly change
   between environments (model name, thresholds, provider choice) belongs
   in `config.py` and `.env.example`, not hardcoded in an agent.

## Common Tasks

### Adding a new agent

1. Create `agents/<name>.py` with a `<name>_node(state: dict) -> dict`
   function following the pattern in `agents/editor.py` or
   `agents/writer.py`: read inputs from `state`, do the work, return only
   the fields you changed (plus `"status": "<new-status>"`).
2. Register the node and its edges in `graph.py`:
   ```python
   from agents.my_new_agent import my_new_agent_node

   workflow.add_node("my_new_agent", my_new_agent_node)
   workflow.add_edge("writer", "my_new_agent")
   ```
3. Add any new fields the agent reads or writes to `BlogState` in
   `state.py`.
4. Write tests in `tests/test_workflow.py` covering the node's pure logic
   (routing functions, parsing, transformations) using
   `LocalResearchProvider` where research is involved.
5. Document the new agent in `ARCHITECTURE.md` (its inputs, outputs, and
   place in the pipeline).

### Adding configuration

1. Add the setting to `config.py` with a sensible default:
   ```python
   MY_NEW_SETTING = os.getenv("MY_NEW_SETTING", "default-value")
   ```
2. Add the corresponding entry to `.env.example` with a short comment.
3. Document the setting in `ARCHITECTURE.md` under Configuration.

### Adding a research provider

1. Create `providers/<name>_research_provider.py` with a class that
   inherits from `ResearchProvider` (`providers/research_provider.py`).
2. Implement `search(self, queries: List[str]) -> List[ResearchResult]`,
   returning normalized `ResearchResult` objects (see
   `providers/local_research_provider.py` for the minimal example).
3. Register it in the factory in `providers/__init__.py`:
   ```python
   if RESEARCH_PROVIDER == "my_provider":
       return MyProvider()
   ```
   and add `RESEARCH_PROVIDER=my_provider` as a documented option in
   `.env.example`.

## Questions

If anything here is unclear, check:

- `ARCHITECTURE.md` for how the system and state model fit together
- `README.md` for a project overview and quick start
- `CLAUDE.md` for repository-specific guidance used by AI coding assistants

If your question isn't answered by any of these, open an issue describing
what you were trying to do.
