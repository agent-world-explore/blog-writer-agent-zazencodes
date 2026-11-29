# CLAUDE.md: AI Agent Development Guide

This file provides instructions for AI agents (like Claude Code) working on this project. It establishes conventions, patterns, and decision-making heuristics to ensure consistent, maintainable contributions.

## Project Context

**Project**: Autonomous Technical Blog Writer
**Tech Stack**: Python, LangGraph, Ollama, DuckDuckGo
**Stage**: Production (v1.0.0)
**Type**: Agentic AI system for autonomous content generation

### What This Project Does

An end-to-end workflow that takes a blog topic and produces a published, human-approved technical article. Uses LangGraph to orchestrate multiple specialized agents (planner, researcher, writer, editor, publisher) with checkpoint support and human-in-the-loop approval.

## Working on This Project

Before writing any code, orient yourself:

- **Read the architecture.** Start with `state.py` to understand `BlogState` — every agent reads from it and returns updates to it. Then skim `graph.py` to see how nodes are wired together and where conditional routing happens (the editor → writer revision loop is the trickiest part of the flow).
- **Understand the provider pattern.** Research is abstracted behind `providers/research_provider.py` (`ResearchProvider`). Agents never talk to DuckDuckGo directly — they go through `providers/__init__.py::get_research_provider()`, which picks an implementation based on `config.RESEARCH_PROVIDER`.
- **Run the tests first.** Before changing anything, run `pytest -m "not slow"` to confirm the baseline is green. If it isn't, stop and investigate rather than building on top of a broken baseline.

## Code Style & Conventions

### Type Hints

Always use type hints on function signatures, including return types. This project's agents take and return plain `dict` (LangGraph node signature), so hint accordingly rather than typing every field individually.

```python
def research_node(state: dict) -> dict:
    """LangGraph node: execute web research using the configured provider."""
    ...
```

### Docstrings

Use a one-line docstring for simple functions. Use a fuller, Google-style docstring (Args/Returns) for anything with non-obvious inputs or side effects.

```python
def _slugify(title: str) -> str:
    """Convert title to URL-safe filename."""
    ...


def synthesize(results: list) -> dict:
    """Combine raw research results into a usable brief.

    Args:
        results: Normalized ResearchResult objects returned by a provider's
            search() call, possibly containing duplicate URLs across queries.

    Returns:
        A dict with keys "research", "research_key_points", and
        "research_sources", ready to merge into BlogState.
    """
    ...
```

### No Comments for "What"

Code should be readable enough that comments aren't needed to explain *what* it does. Reserve comments for *why* — a non-obvious decision, a workaround, or a business rule that isn't visible in the code itself.

```python
# Bad: restates the code
# Increment revision count by 1
revision_count += 1

# Good: explains the reasoning
# Editor just rejected for the first time; this is revision #1,
# not #0, so should_revise() compares against MAX_REVISIONS correctly.
revision_count = 1
```

### Variable Naming

Use semantic, descriptive names — not abbreviations. Optimize for the next reader (human or agent), not for fewer keystrokes.

```python
# Bad
res = provider.search(qs)
kp = res["key_points"]

# Good
research_results = provider.search(research_queries)
key_points = research_results["research_key_points"]
```

## State Management

- **`BlogState` (in `state.py`) is the single source of truth.** Every piece of data that flows between agents lives there — inputs, planner outputs, research outputs, writer outputs, editor outputs, and workflow tracking fields like `status` and `errors`.
- **Agent pattern**: read what you need from `state`, compute your result, return a `dict` of only the fields you're updating. LangGraph merges your returned dict into the shared state.
- **Never modify state in-place.** Don't mutate `state["outline"].append(...)` or similar — build new values and return them.
- **All communication between agents happens through state.** Agents should not call each other directly or share data through globals.
- **Never create hidden module-level variables** to smuggle data between calls (e.g., a module-level cache that a later node depends on). If a later step needs a value, it belongs in `BlogState`.
- **On failure, add to `state["errors"]`** rather than letting an exception propagate. `errors` is defined with `Annotated[List[str], operator.add]`, so returned lists are appended, not overwritten.

Example of the proper agent pattern:

```python
def editor_node(state: dict) -> dict:
    """LangGraph node: evaluate article and return structured feedback."""
    article = state["article"]
    outline = state["outline"]
    revision_count = state.get("revision_count", 0)

    # ... compute score, approved, feedback ...

    return {
        "editor_score": score,
        "editor_approved": approved,
        "editor_feedback": feedback,
        "editor_issues": issues,
        "revision_count": revision_count,
        "status": "edited",
    }
```

## Error Handling

- **Don't raise exceptions inside agent nodes.** An uncaught exception halts the entire LangGraph workflow, losing work that earlier agents already produced.
- **Catch expected failure modes** (network errors, malformed LLM output, missing config) and append a descriptive message to `state["errors"]`.
- **Set reasonable fallback values** so downstream agents still have something usable to work with, even in a degraded form.
- **Let the workflow continue.** A partially-successful run (e.g., publish falls back to a local file save) is almost always better than a crashed run.

```python
try:
    md_data = _github_commit_file(md_path, file_content.encode("utf-8"), message)
    return {
        "published_url": md_data.get("content", {}).get("html_url", ""),
        "status": "published",
    }
except httpx.HTTPStatusError as e:
    error_msg = f"GitHub API error: {e.response.status_code} - {e.response.text[:200]}"
    return {
        "status": "published_local",
        "errors": [error_msg],
    }
```

## Configuration

- **Never hardcode settings** — model names, thresholds, URLs, credentials, feature flags — directly in agent code.
- **Use `config.py` for all settings.** It loads from environment variables via `python-dotenv`, with sensible defaults.
- **Pattern**: `from config import SETTING`, then use `SETTING` directly.

```python
from config import MIN_EDITOR_SCORE

approved = parsed.get("approved", False) or score >= MIN_EDITOR_SCORE
```

- **If you add a new setting**: add it to `config.py` (with a default), add the corresponding entry to `.env.example`, and document its purpose in `ARCHITECTURE.md`.

## Testing Your Code

- **Use the local research provider for deterministic tests.** `RESEARCH_PROVIDER=local` (or directly instantiating `LocalResearchProvider`) returns fake-but-plausible results without network calls, so tests are fast and reproducible.
- **Run**: `pytest -m "not slow"` for the default test suite. Tests marked `@pytest.mark.slow` hit real network services (e.g., live DuckDuckGo) and are excluded by default.

```python
from providers.local_research_provider import LocalResearchProvider


class TestLocalResearchProvider:
    """Tests for the mock research provider."""

    def test_search_returns_results(self):
        provider = LocalResearchProvider()
        results = provider.search(["python async", "fastapi tutorial"])

        assert len(results) == 2
        assert all(r.query for r in results)
        assert all(r.title for r in results)
```

## Research Provider Pattern

- **Never import `providers/duckduckgo_research_provider.py` (`DuckDuckGoResearchProvider`) directly from agent code.** It hits real network services and makes tests slow, flaky, and dependent on external availability.
- **Use the abstract `ResearchProvider` interface** (`providers/research_provider.py`) via the factory in `providers/__init__.py::get_research_provider()`, which selects an implementation based on `config.RESEARCH_PROVIDER`.
- **This allows tests to swap in `LocalResearchProvider`** without touching agent code, keeping the research agent itself provider-agnostic.

```python
from providers import get_research_provider

def research_node(state: dict) -> dict:
    """LangGraph node: execute web research using the configured provider."""
    provider = get_research_provider()
    results = provider.search(state["research_queries"])
    ...
```

## Adding Features

### New Agent

1. Create a new file in `agents/` (e.g., `agents/summarizer.py`) with a single node function following the `(state: dict) -> dict` signature.
2. Implement the function: read the fields you need from `state`, compute, return a dict of updates plus a `status` field.
3. Register the node and wire its edges in `graph.py` (`workflow.add_node(...)`, `workflow.add_edge(...)` or `add_conditional_edges(...)`).
4. Add tests under `tests/`, using `LocalResearchProvider` or plain dicts as fixtures — avoid live LLM/network calls in the default test run.
5. Document the new agent's role and its state contract in `ARCHITECTURE.md`.

### New Agent Configuration

1. If the agent needs new state fields, add them to `BlogState` in `state.py`.
2. Add matching default values to `initial_state` in `main.py` so the field exists before any node runs.
3. Ensure the agent always returns every field it's responsible for, even on the fallback/error path, so state never has missing keys downstream.

### Modifying an Existing Agent

1. Respect the existing state contract — don't rename or remove fields other agents depend on without checking all consumers.
2. Test edge cases explicitly: empty outline, malformed LLM JSON output, max revision count reached, missing research results, etc.
3. Update the function's docstring and the relevant section of `ARCHITECTURE.md` to reflect the new behavior.

## Common Mistakes to Avoid

1. **Modifying state in-place** — mutating lists/dicts pulled from `state` instead of returning new values breaks LangGraph's merge semantics and makes bugs hard to trace.
2. **Hardcoding config** — magic numbers, model names, or URLs in agent code instead of reading from `config.py` make behavior inconsistent across environments.
3. **Importing concrete providers** — reaching for `DuckDuckGoResearchProvider` directly instead of the `ResearchProvider` interface couples agents to a specific implementation and breaks test isolation.
4. **Side effects in agents** (except publisher/image agents) — writing files, calling external APIs, or printing to disk from agents like the planner or editor makes the workflow harder to reason about and test.
5. **Silent failures** — swallowing an exception without recording it in `state["errors"]` hides problems from the human reviewer and from debugging.
6. **Vague docstrings** — "does stuff" or missing docstrings entirely leave the next contributor (human or AI) guessing at intent.
7. **Over-commenting code** — narrating obvious code line-by-line adds noise; save comments for genuine "why" explanations.

## When to Ask Humans

Some decisions need human judgment rather than autonomous action. Pause and ask before:

- **Changing the `BlogState` schema** in ways that remove or rename existing fields — this can silently break other agents.
- **Adding new external dependencies** (new Python packages, new third-party APIs/services) — these have cost, security, and maintenance implications.
- **Making breaking API changes** — e.g., changing `main.py` CLI arguments or the shape of data returned to consumers of this workflow.
- **Restructuring the workflow graph in a major way** — e.g., changing the revision loop, removing human-in-the-loop approval, or reordering phases in `main.py`.

## References

- `ARCHITECTURE.md` — Technical design, data flow, components
- `CONTRIBUTING.md` — Setup, testing, submitting PRs
- `README.md` — Quick start and overview
- `state.py` — `BlogState` definition (source of truth for workflow data)
- `graph.py` — Workflow edges and routing

## Quick Checklist for PRs

- [ ] Type hints on all function signatures
- [ ] Docstrings on new/modified functions
- [ ] Tests for new code (use local provider)
- [ ] Tests pass: `pytest -m "not slow"`
- [ ] No hardcoded settings (use `config.py`)
- [ ] State updates returned as a dict (not mutated)
- [ ] Errors appended to `state["errors"]`
- [ ] Documentation updated (`ARCHITECTURE.md` or `CONTRIBUTING.md`)
- [ ] Commit messages clear and descriptive
- [ ] No commented-out code or debug prints

## Asking for Help

If something is unclear, check in this order: `ARCHITECTURE.md` for how a component fits into the overall design, `CONTRIBUTING.md` for setup and workflow questions, the relevant agent's source file and docstrings for behavior details, and `tests/test_workflow.py` for concrete examples of expected inputs and outputs. If the answer still isn't clear after that, it's a signal to ask a human rather than guess — see "When to Ask Humans" above.

These conventions exist to keep the codebase consistent and easy to reason about as it grows — treat them as guidance for quality, not as rigid rules. When a convention genuinely doesn't fit a situation, use good judgment and explain the deviation.
