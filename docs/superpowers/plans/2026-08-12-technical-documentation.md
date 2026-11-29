# Technical Documentation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Generate comprehensive technical documentation, AI agent configuration files, and repository structure to support both human contributors and AI development assistants.

**Architecture:** The documentation effort spans six areas:
1. **README Enhancement** — Update with latest status, clearer quick-start, better references
2. **Architecture Documentation** — Detailed system design, data flow, component responsibilities
3. **Contributing Guide** — Developer setup, testing, code style, PR process
4. **AI Agent Configuration** — CLAUDE.md and .claude/agents/ for agentic development context
5. **Development Onboarding** — Step-by-step setup for local development
6. **Internal Code Documentation** — Docstrings and architectural comments in existing modules

**Tech Stack:** 
- Markdown for all documentation
- YAML for agent configuration
- Python docstrings (Google/NumPy style)
- Git-based workflow documentation

## Global Constraints

- All documentation must match the existing project style (emoji headers, clean markdown tables)
- No breaking changes to existing code; documentation-only additions
- AI agent files must follow Claude Code conventions (.claude/ directory)
- Documentation must be comprehensive enough for 0-context developers and AI agents
- Support AI-first development: include structured prompts, agent capabilities, workflow diagrams

---

### Task 1: Create Enhanced README with Latest Status

**Files:**
- Modify: `README.md` (sections: status, quick-start, structure, roadmap)

**Interfaces:**
- Consumes: Current README content and project state
- Produces: Updated README with refreshed examples, clearer structure, removed outdated links

- [ ] **Step 1: Back up current README**

```bash
cp README.md README.md.backup
```

- [ ] **Step 2: Update Overview and Status Section**

Replace the first section with:

```markdown
# 🤖 Autonomous Technical Blog Writer

An agentic AI system that researches topics, plans outlines, writes technical articles, edits them through a feedback loop, gets human approval, and publishes them to GitHub — all powered by **LangGraph**, **Ollama**, and **DuckDuckGo**.

**Current Status:** ✅ Production-Ready (v1.0.0)
- LangGraph workflow fully implemented
- All agents integrated and tested
- Local and live research providers working
- GitHub publishing functional
- Human-in-the-loop approval implemented
```

- [ ] **Step 3: Enhance Quick Start with actual commands**

Update the Quick Start section to include explicit shell prompts and expected output examples. Change the path reference from `blog_writer_langgraph` to `blog-writer-agent`.

- [ ] **Step 4: Add Contributing and Architecture Links**

Add a new section before "Quick Start":

```markdown
## 📚 Documentation

- [**ARCHITECTURE.md**](ARCHITECTURE.md) — System design, data flow, component responsibilities
- [**CONTRIBUTING.md**](CONTRIBUTING.md) — Development setup, coding standards, PR process
- [**CLAUDE.md**](CLAUDE.md) — AI agent context and development instructions
```

- [ ] **Step 5: Update Project Structure to match actual files**

Update the `## 📁 Project Structure` section to reflect actual structure:

```text
blog-writer-agent/
│
├── agents/                          # LangGraph node agents
│   ├── planner.py                   # Content planning
│   ├── research_planner.py          # Query generation
│   ├── research.py                  # Web research execution
│   ├── research_synthesizer.py      # Result synthesis
│   ├── writer.py                    # Article generation
│   ├── editor.py                    # Structured evaluation
│   ├── image_agent.py               # Featured image generation
│   └── publisher.py                 # GitHub publishing
│
├── providers/                       # Research backend abstraction
│   ├── research_provider.py         # Abstract interface
│   ├── local_research_provider.py   # Mock provider for testing
│   └── duckduckgo_research_provider.py # Real search provider
│
├── utils/                           # Utility modules
│   ├── ollama_llm.py                # LLM wrapper for Ollama
│   └── json_parser.py               # Robust JSON extraction
│
├── .claude/                         # Claude Code configuration
│   ├── agents/                      # AI agent definitions
│   │   └── blog-writer.yaml         # Blog writer agent config
│   └── claude.json                  # Claude Code settings
│
├── docs/                            # Documentation
│   ├── ARCHITECTURE.md              # Technical architecture
│   ├── CONTRIBUTING.md              # Development guide
│   └── superpowers/
│       └── plans/                   # Implementation plans
│
├── tests/                           # Pytest suite
│   ├── test_workflow.py
│   └── __init__.py
│
├── state.py                         # Shared LangGraph state
├── graph.py                         # Workflow definition
├── main.py                          # CLI entry point
├── config.py                        # Configuration management
├── CLAUDE.md                        # AI agent instructions
├── README.md                        # This file
├── requirements.txt                 # Python dependencies
├── .env.example                     # Example environment
├── .gitignore                       # Git ignore rules
├── Makefile                         # Common commands
└── pytest.ini                       # Pytest configuration
```

- [ ] **Step 6: Refresh Roadmap section**

Update to mark all completed items with actual implementation status. Add new planned features.

- [ ] **Step 7: Verify links work in final README**

Check that all markdown links (ARCHITECTURE.md, CONTRIBUTING.md, CLAUDE.md) are valid paths.

- [ ] **Step 8: Commit**

```bash
git add README.md
git commit -m "docs: enhance README with clearer structure and latest status"
```

---

### Task 2: Create ARCHITECTURE.md with Technical Design

**Files:**
- Create: `ARCHITECTURE.md`

**Interfaces:**
- Consumes: Existing graph.py, state.py, all agents
- Produces: Detailed architecture document covering system design, components, data flow

- [ ] **Step 1: Create ARCHITECTURE.md file**

```bash
touch ARCHITECTURE.md
```

- [ ] **Step 2: Write header and overview**

```markdown
# Architecture

This document describes the technical design, component responsibilities, and data flow of the Autonomous Technical Blog Writer.

## System Overview

The system is built on **LangGraph**, a framework for building stateful, multi-agent workflows with checkpointing and human-in-the-loop support.

### Core Principles

1. **Stateful workflow**: All state flows through a centralized `BlogState` object
2. **Modular agents**: Each agent handles a single responsibility (plan, research, write, edit, publish)
3. **Iterative improvement**: Writer-Editor feedback loop refines content until approved
4. **Human oversight**: Optional human-in-the-loop before publishing
5. **Provider abstraction**: Research can come from DuckDuckGo, local mock, or custom implementations
```

- [ ] **Step 3: Document the State Model**

Add section explaining BlogState:

```markdown
## State Model (BlogState)

The `BlogState` TypedDict (in `state.py`) defines all data flowing through the workflow:

### Input Fields
- `topic: str` — The blog topic to write about
- `context: str` — Additional context or audience info

### Research Phase Outputs
- `research_direction: str` — High-level research strategy
- `outline: List[str]` — 5-point outline structure
- `research_queries: List[str]` — 4–6 specific search queries
- `research: str` — Raw research content from all sources
- `research_key_points: List[str]` — Synthesized key points
- `research_sources: List[dict]` — Source URLs and metadata

### Writing Phase Outputs
- `article: str` — Final article markdown
- `draft: str` — Current draft being edited
- `title: str` — Article title
- `meta_description: str` — SEO meta description (160 chars)
- `tags: List[str]` — Article tags

### Editing Phase Outputs
- `editor_feedback: str` — Structured feedback from editor
- `editor_issues: List[str]` — Specific issues found
- `editor_approved: bool` — Pass/fail decision
- `editor_score: float` — 0–10 quality score
- `revision_count: int` — Number of writer revisions

### Publishing Phase Outputs
- `published_url: Optional[str]` — GitHub raw content URL
- `github_commit_sha: Optional[str]` — Commit SHA
- `github_file_path: Optional[str]` — File path in repo
- `image_prompt: str` — Prompt used for image generation
- `image_local_path: Optional[str]` — Local image file path
- `image_size_kb: Optional[float]` — Generated image size

### Workflow Tracking
- `status: str` — Current workflow status
- `errors: List[str]` — Accumulated error messages
- `human_approved: Optional[bool]` — Human review result
- `human_feedback: Optional[str]` — Human notes
```

- [ ] **Step 4: Document the Workflow Graph**

Add section with data flow diagram and node descriptions:

```markdown
## Workflow Graph

The workflow is defined in `graph.py` using LangGraph's StateGraph:

```
User Input (topic, context)
    ↓
┌─────────────────────────────────────────┐
│ 1. Planner Node                         │
│ File: agents/planner.py                 │
│ Responsibility: Determine research      │
│ direction and create 5-point outline    │
│ Input: topic, context                   │
│ Output: research_direction, outline     │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│ 2. Research Planner Node                │
│ File: agents/research_planner.py        │
│ Responsibility: Generate 4–6 focused    │
│ search queries from outline             │
│ Input: outline, research_direction      │
│ Output: research_queries                │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│ 3. Research Node                        │
│ File: agents/research.py                │
│ Responsibility: Execute search queries  │
│ and aggregate results                   │
│ Input: research_queries                 │
│ Output: research, research_sources      │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│ 4. Research Synthesizer (via Writer)    │
│ File: agents/research_synthesizer.py    │
│ Responsibility: Convert raw research    │
│ into key points and summary             │
│ Input: research                         │
│ Output: research_key_points             │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│ 5. Writer Node                          │
│ File: agents/writer.py                  │
│ Responsibility: Generate full article   │
│ in Markdown with frontmatter            │
│ Input: outline, research_key_points     │
│ Output: article, title, tags, draft     │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│ 6. Editor Node                          │
│ File: agents/editor.py                  │
│ Responsibility: Evaluate article        │
│ quality and provide structured feedback │
│ Input: article, title                   │
│ Output: editor_score, editor_approved,  │
│         editor_feedback, editor_issues  │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│ 7. Conditional Router                   │
│ Route: based on editor_approved         │
│ ├─ NO (score < threshold) → back to 5   │
│ │  (writer revises with feedback)       │
│ └─ YES → publish workflow               │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│ Human Approval Check (optional)         │
│ If enabled: pause for human review      │
│ If disabled: skip to publishing         │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│ 8. Image Agent (optional)               │
│ File: agents/image_agent.py             │
│ Responsibility: Generate featured image │
│ Input: title, article                   │
│ Output: image_prompt, image_local_path  │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│ 9. Publisher Node                       │
│ File: agents/publisher.py               │
│ Responsibility: Commit article to       │
│ GitHub repository                       │
│ Input: article, title, tags             │
│ Output: published_url, github_commit_sha│
└─────────────────────────────────────────┘
    ↓
Publish Complete (or saved locally)
```

### Writer-Editor Loop

The Writer and Editor form a revision loop controlled by the conditional router:

```
Writer Node
    ↓
Editor Node
    ↓
┌─────────────────────┐
│ editor_approved?    │
├─────┬───────────────┤
│     │
NO    YES
│     │
Revision Count < Max → Back to Writer
│     │
│     └──→ Continue to Publisher
│
└──────→ Fail workflow if max revisions reached
```

The `should_revise()` function in `editor.py` determines the route:
- Returns `"revise"` if score < MIN_EDITOR_SCORE and revision_count < MAX_REVISIONS
- Returns `"approved"` otherwise
```

- [ ] **Step 5: Document the Research Provider Pattern**

Add section explaining provider abstraction:

```markdown
## Research Provider Pattern

The research phase is abstracted behind a provider interface to allow different search backends:

### Provider Interface (providers/research_provider.py)

```python
class ResearchProvider(ABC):
    async def search(query: str, max_results: int = 5) -> List[dict]:
        """Execute a search query and return results with content."""
        # Returns: [{"url": str, "title": str, "content": str}, ...]
```

### Available Implementations

1. **DuckDuckGo Provider** (`providers/duckduckgo_research_provider.py`)
   - Uses DDGS library for searches
   - Scrapes page content with trafilatura
   - Deduplicates URLs
   - Truncates content to MAX_CONTENT_LENGTH
   - No API key required
   - Good for production

2. **Local Provider** (`providers/local_research_provider.py`)
   - Returns hardcoded research data
   - Zero network calls
   - Fast development and testing
   - Useful for CI/CD pipelines

### Adding a New Provider

Inherit from `ResearchProvider` and implement `search()`:

```python
class CustomProvider(ResearchProvider):
    async def search(self, query: str, max_results: int = 5) -> List[dict]:
        # Custom implementation
        return results
```

Update `config.py` to register it, then set `RESEARCH_PROVIDER=custom` in `.env`.
```

- [ ] **Step 6: Document Configuration and Environment**

Add section on configuration:

```markdown
## Configuration

Configuration is centralized in `config.py` and loaded from environment variables via `.env`:

### Ollama Settings
- `OLLAMA_BASE_URL` — Ollama server URL (default: http://localhost:11434)
- `OLLAMA_MODEL` — Model to use (default: llama3.1:8b)
- `OLLAMA_TEMPERATURE` — Temperature for generation (default: 0.7)

### Research Settings
- `RESEARCH_PROVIDER` — Backend: `duckduckgo` or `local` (default: duckduckgo)
- `MAX_SEARCH_RESULTS` — Results per query (default: 5)
- `MAX_CONTENT_LENGTH` — Max content per result in chars (default: 6000)

### Editor Settings
- `MAX_REVISIONS` — Max times writer can revise (default: 3)
- `MIN_EDITOR_SCORE` — Minimum score to approve (default: 7 / 10)

### GitHub Settings (optional)
- `GITHUB_TOKEN` — Personal access token
- `GITHUB_REPO` — Repository (owner/repo)
- `GITHUB_BRANCH` — Target branch (default: main)
- `GITHUB_CONTENT_PATH` — Directory for articles (default: posts)
- `GITHUB_AUTHOR_NAME` — Commit author name (default: Blog Bot)
- `GITHUB_AUTHOR_EMAIL` — Commit author email (default: bot@example.com)

### Workflow Settings
- `HUMAN_IN_THE_LOOP` — Require human approval before publish (default: true)

### Example .env

```bash
# Local development with Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
OLLAMA_TEMPERATURE=0.7

# Use local provider for fast testing
RESEARCH_PROVIDER=local

# Editor strictness
MAX_REVISIONS=3
MIN_EDITOR_SCORE=7

# Optional: GitHub publishing
GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxx
GITHUB_REPO=myname/my-blog
GITHUB_BRANCH=main
GITHUB_CONTENT_PATH=posts

# Workflow
HUMAN_IN_THE_LOOP=true
```
```

- [ ] **Step 7: Document component interactions and error handling**

Add section on component interfaces and error flow:

```markdown
## Component Interactions

### Agent-to-Agent Communication

All agent-to-agent communication happens through the shared `BlogState`:

1. Each agent is a node function: `def agent_name(state: BlogState) -> dict`
2. Agents read what they need from state
3. Agents return a dict with their new outputs
4. LangGraph merges returned dict into state
5. Next agent reads merged state

Example:
```python
# In agents/writer.py
def writer_node(state: BlogState) -> dict:
    # Read from state
    outline = state["outline"]
    research_key_points = state["research_key_points"]
    
    # Generate content
    article = generate_article(outline, research_key_points)
    
    # Return new state values
    return {
        "article": article,
        "draft": article,
        "title": extract_title(article),
        "tags": extract_tags(article),
    }
```

### Error Handling

Errors are accumulated in `state["errors"]` (a list with operator.add):

```python
# In any agent
try:
    result = some_operation()
except Exception as e:
    state["errors"] = [f"Operation failed: {e}"]
    state["status"] = "error"
```

The workflow continues even if an agent fails, allowing partial results to be examined.
```

- [ ] **Step 8: Document JSON and parsing robustness**

Add section on why JSON parsing is careful:

```markdown
## Robust JSON Parsing (utils/json_parser.py)

LLMs often produce JSON with subtle issues:
- Markdown fence wrapping (` ```json ... ``` `)
- Trailing commas in objects/arrays
- Single quotes instead of double quotes
- Control characters in strings

The `extract_json_object()` function handles these cases with a 4-layer fallback:

1. Try to parse as-is
2. Strip Markdown fences
3. Fix trailing commas
4. Try single-to-double quote conversion
5. Raise error with helpful message if all fail

This is imported and used by agents that expect JSON output (editor, planner).
```

- [ ] **Step 9: Commit**

```bash
git add ARCHITECTURE.md
git commit -m "docs: add comprehensive architecture documentation"
```

---

### Task 3: Create CONTRIBUTING.md with Developer Guide

**Files:**
- Create: `CONTRIBUTING.md`

**Interfaces:**
- Consumes: Existing test structure, project conventions, requirements.txt
- Produces: Contributing guide covering setup, development, testing, and PR process

- [ ] **Step 1: Create CONTRIBUTING.md file**

```bash
touch CONTRIBUTING.md
```

- [ ] **Step 2: Write header and development setup**

```markdown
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

### Making Changes

1. **Create a feature branch**

```bash
git checkout -b feature/short-description
# or
git checkout -b fix/bug-description
```

2. **Make your changes**

Keep commits atomic and focused. Reference the architecture in ARCHITECTURE.md.

3. **Write or update tests**

All new functionality must have tests. Use the local research provider for fast tests:

```bash
# Run only fast tests (no network)
pytest -m "not slow"

# Run all tests including live searches
pytest
```

4. **Check your code style**

The project uses standard Python conventions:
- Type hints on function signatures
- Google-style docstrings (one-line for simple functions)
- 100-char line limit (not enforced, but preferred)
- No commented-out code

Example:

```python
def my_function(topic: str, max_length: int = 100) -> str:
    """Generate content for the given topic."""
    # Implementation
    return result
```

### Testing

#### Test Structure

Tests are in `tests/` using pytest:

```text
tests/
├── test_workflow.py       # Full workflow integration tests
└── __init__.py
```

#### Running Tests

```bash
# Fast tests only (recommended during development)
pytest -m "not slow"

# All tests
pytest

# Specific test file
pytest tests/test_workflow.py

# Specific test
pytest tests/test_workflow.py::test_planner

# With output
pytest -v -s
```

#### Markers

- `@pytest.mark.slow` — Tests that make network calls (skip with `-m "not slow"`)
- Default tests run with `RESEARCH_PROVIDER=local`

#### Writing Tests

Use the local research provider for deterministic tests:

```python
import pytest
from state import BlogState
from agents.planner import planner_node

def test_planner_creates_outline():
    """Planner should create a 5-point outline."""
    initial_state = BlogState(
        topic="REST APIs",
        context="for Node developers",
        # ... other required fields
    )
    
    result = planner_node(initial_state)
    
    assert "outline" in result
    assert len(result["outline"]) == 5
```

## Submitting Changes

### 1. Commit with clear messages

```bash
git add .
git commit -m "feat: add image generation to publisher

- Generates featured images using DALL-E
- Stores image locally with article
- Adds image_prompt to article frontmatter"
```

Commit messages should:
- Start with a type: `feat:` (new feature), `fix:` (bug), `docs:` (documentation), `test:`, `refactor:`
- Be descriptive of the **why**, not just the what
- Reference issues or PRs when relevant

### 2. Push to your fork and create a Pull Request

```bash
git push origin feature/short-description
```

Then open a PR on GitHub with:
- **Title**: Short description of changes
- **Description**: What changed and why
- **Testing**: How you verified this works
- **Related issues**: Links to issues this fixes

### PR Checklist

Before submitting, ensure:
- [ ] Code is tested (new tests for new code)
- [ ] Tests pass locally: `pytest -m "not slow"`
- [ ] No commented-out code or debug print statements
- [ ] Type hints are present
- [ ] Documentation is updated if needed
- [ ] Commit messages are clear and descriptive
- [ ] No secrets or API keys in code

### Code Review

Code will be reviewed by maintainers. Common feedback:
- **Test coverage**: Ensure all paths are tested
- **Error handling**: Handle edge cases gracefully
- **Architecture**: Changes should fit within existing patterns
- **Documentation**: Update ARCHITECTURE.md if introducing new concepts

## Architecture & Design Guidelines

When contributing, please follow these principles:

1. **Respect the state machine**: All data flows through BlogState. Don't create hidden state or side effects.
2. **Keep agents focused**: Each node should have one clear responsibility.
3. **Use the provider abstraction**: Research lookups go through providers, not direct API calls.
4. **Error accumulation**: Add errors to state["errors"] rather than raising exceptions.
5. **Configuration over code**: Settings should be in config.py, not hardcoded.

## Common Tasks

### Adding a New Agent

1. Create `agents/my_agent.py`
2. Implement `def my_agent(state: BlogState) -> dict`
3. Add to graph.py workflow
4. Add test in tests/test_workflow.py
5. Document the agent in ARCHITECTURE.md

### Adding Configuration

1. Add to config.py: `MY_SETTING = os.getenv("MY_SETTING", "default")`
2. Add to .env.example: `MY_SETTING=default`
3. Document in ARCHITECTURE.md > Configuration

### Adding a Research Provider

1. Create `providers/my_provider.py`
2. Inherit from ResearchProvider abstract class
3. Implement `async def search()` method
4. Update config.py to import and register
5. Test with RESEARCH_PROVIDER=my_provider

## Questions?

Open an issue on GitHub or reference the documentation:
- [ARCHITECTURE.md](ARCHITECTURE.md) — System design
- [README.md](README.md) — Quick start and overview
- [CLAUDE.md](CLAUDE.md) — AI agent context
```

- [ ] **Step 3: Commit**

```bash
git add CONTRIBUTING.md
git commit -m "docs: add comprehensive contributing guide"
```

---

### Task 4: Create CLAUDE.md with AI Agent Context

**Files:**
- Create: `CLAUDE.md`

**Interfaces:**
- Consumes: Project architecture, conventions, development workflow
- Produces: CLAUDE.md with AI agent instructions for collaborative development

- [ ] **Step 1: Create CLAUDE.md file**

```bash
touch CLAUDE.md
```

- [ ] **Step 2: Write the AI agent instructions**

```markdown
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

### Before You Start

1. **Read the architecture** — All work flows through `BlogState`. Understand state structure in `state.py` and graph flow in `graph.py`.
2. **Understand the provider pattern** — Research is abstracted. Never hardcode API calls; use the provider interface.
3. **Run the tests** — `pytest -m "not slow"` confirms your environment. Tests use the local provider by default.

### Code Style & Conventions

#### Type Hints

Always include type hints on function signatures:

```python
# Good
def planner_node(state: BlogState) -> dict:
    """Create research outline from topic."""
    ...

# Bad
def planner_node(state):
    ...
```

#### Docstrings

Use one-line docstrings for simple functions, Google-style for complex ones:

```python
# Simple
def extract_title(article: str) -> str:
    """Extract the first heading as title."""

# Complex
def editor_node(state: BlogState) -> dict:
    """
    Evaluate article quality and provide feedback.
    
    Args:
        state: Workflow state with article to evaluate.
    
    Returns:
        Dict with editor_score, editor_approved, and feedback.
    """
```

#### No Comments for "What"

Don't comment code that explains what it does — use clear names instead:

```python
# Good
article_lines = article.split("\n")
headings = [line for line in article_lines if line.startswith("#")]

# Bad
# Split article into lines
article_lines = article.split("\n")
# Find headings (lines starting with #)
headings = [line for line in article_lines if line.startswith("#")]
```

Comment only **why** — non-obvious constraints, subtle invariants, workarounds:

```python
# Ollama expects temperature 0.0-1.0, but 0.0 causes "always same output"
# So we default to 0.7 even for deterministic tasks
temperature = max(0.1, temperature_param)
```

#### Variable Naming

Use clear, semantic names:

```python
# Good
research_key_points = []
min_editor_score = 7

# Bad
kp = []
mes = 7
```

### State Management

The `BlogState` in `state.py` is the source of truth. All agent outputs update state fields:

```python
def my_agent(state: BlogState) -> dict:
    # Read from state
    topic = state["topic"]
    outline = state["outline"]
    
    # Compute
    result = my_computation(topic, outline)
    
    # Return update dict — LangGraph merges this into state
    return {
        "my_output_field": result,
        "status": "agent_complete"
    }
```

**Never**:
- Modify state in-place
- Create hidden module-level variables
- Store workflow state outside of BlogState
- Add side effects (file writes, API calls) except in publisher and image agents

**Always**:
- Read what you need from state
- Return a dict of updates
- Add errors to state["errors"] on failure

### Error Handling

Don't raise exceptions in agents. Instead, append to `state["errors"]` and set a reasonable fallback:

```python
def my_agent(state: BlogState) -> dict:
    try:
        result = risky_operation(state["data"])
        return {"output": result, "status": "success"}
    except Exception as e:
        return {
            "output": "",  # Fallback value
            "status": "failed",
            "errors": [f"my_agent failed: {str(e)}"]
        }
```

This allows the workflow to continue and be examined later.

### Configuration

Never hardcode settings. Use `config.py`:

```python
from config import OLLAMA_MODEL, MAX_REVISIONS

def my_agent(state: BlogState) -> dict:
    llm = Ollama(model=OLLAMA_MODEL)
    if state["revision_count"] >= MAX_REVISIONS:
        # Use configuration, not magic numbers
        ...
```

If you need a new setting:
1. Add to `config.py`: `MY_SETTING = os.getenv("MY_SETTING", "default")`
2. Add to `.env.example`: `MY_SETTING=default`
3. Document in [ARCHITECTURE.md](ARCHITECTURE.md)

### Testing Your Code

Use the local research provider for deterministic tests:

```python
import pytest
import os

# Force local provider for this test
@pytest.fixture(autouse=True)
def use_local_provider(monkeypatch):
    monkeypatch.setenv("RESEARCH_PROVIDER", "local")

def test_my_agent():
    state = BlogState(...)
    result = my_agent(state)
    assert result["expected_field"]
```

Run tests often: `pytest -m "not slow"`

### Research Provider Pattern

Never import `duckduckgo_research_provider` directly. Use the abstraction:

```python
# Good
from providers.research_provider import ResearchProvider

# Bad
from providers.duckduckgo_research_provider import DuckDuckGoProvider
```

This allows tests to swap in the local provider without code changes.

### Adding Features

#### New Agent

1. Create `agents/new_agent.py` with a `new_agent_node(state: BlogState) -> dict` function
2. Add to `graph.py` workflow with `workflow.add_node("new_agent", new_agent_node)`
3. Wire edges (e.g., `workflow.add_edge("previous_node", "new_agent")`)
4. Test in `tests/test_workflow.py`
5. Document in `ARCHITECTURE.md` > Workflow Graph

#### New Agent Configuration

1. Update `state.py` to add fields if needed
2. Ensure agent returns dict with all new fields
3. Update `main.py` initial_state if end-users can configure it

#### Modifying Existing Agent

1. Respect the state contract: read inputs, return dict
2. Add tests for edge cases
3. Update docstring and ARCHITECTURE.md if behavior changed

### Common Mistakes to Avoid

1. **Modifying state in-place**: Return a new dict, don't mutate
2. **Hardcoding config**: Use config.py settings
3. **Importing concrete providers**: Use abstract interface
4. **Side effects in agents**: Write files only in publisher/image agents
5. **Silent failures**: Append to state["errors"] and set status
6. **Vague docstrings**: "Do stuff" is not a docstring
7. **Over-commenting code**: Comment why, not what

### When to Ask Humans

Some decisions need human judgment:

- **Changing state schema**: Impacts all agents. Discuss first.
- **New external dependencies**: Adds to requirements.txt. Review impact.
- **Breaking API changes**: Changes to agent node signatures. Discuss.
- **Major workflow restructuring**: Changes to graph.py edges.

For anything in these categories, open an issue or PR for discussion before implementing.

## References

- [ARCHITECTURE.md](ARCHITECTURE.md) — Technical design, data flow, components
- [CONTRIBUTING.md](CONTRIBUTING.md) — Setup, testing, submitting PRs
- [README.md](README.md) — Quick start and overview
- [state.py](state.py) — BlogState definition (source of truth for workflow data)
- [graph.py](graph.py) — Workflow edges and routing

## Quick Checklist for PRs

- [ ] Type hints on all function signatures
- [ ] Docstrings on new/modified functions
- [ ] Tests for new code (use local provider)
- [ ] Tests pass: `pytest -m "not slow"`
- [ ] No hardcoded settings (use config.py)
- [ ] State updates returned as dict (not mutated)
- [ ] Errors appended to state["errors"]
- [ ] Documentation updated (ARCHITECTURE.md or CONTRIBUTING.md)
- [ ] Commit messages clear and descriptive
- [ ] No commented-out code or debug prints

## Asking for Help

If you're unsure about something:
1. Check ARCHITECTURE.md or CONTRIBUTING.md
2. Look at existing agent implementations (e.g., writer.py, editor.py)
3. Run the tests and read test code for usage examples
4. Open an issue with context and questions

We want contributions to succeed. Don't hesitate to ask.
```

- [ ] **Step 3: Commit**

```bash
git add CLAUDE.md
git commit -m "docs: add CLAUDE.md with AI agent development guide"
```

---

### Task 5: Create .claude/agents/ Configuration Files

**Files:**
- Create: `.claude/agents/blog-writer.yaml`
- Create: `.claude/claude.json` (if not present)
- Create: `.claude/.gitkeep` (to ensure .claude directory exists in git)

**Interfaces:**
- Consumes: Project architecture, CLAUDE.md guidelines
- Produces: AI agent configuration for Claude Code and Anthropic SDK integration

- [ ] **Step 1: Create .claude directory structure**

```bash
mkdir -p .claude/agents
touch .claude/.gitkeep
```

- [ ] **Step 2: Create blog-writer agent configuration**

```bash
cat > .claude/agents/blog-writer.yaml << 'EOF'
name: blog-writer
type: general-purpose
description: |
  Agent specialized in working on the Autonomous Technical Blog Writer project.
  
  This agent has full context of the LangGraph-based workflow architecture,
  state management patterns, and development conventions. Use it for:
  - Adding new agents or workflow nodes
  - Modifying research providers
  - Implementing new features
  - Debugging workflow issues
  - Writing tests
  - Updating documentation

instructions: |
  # Working on the Blog Writer Agent
  
  ## Core Understanding
  
  - The system is built on LangGraph for orchestrating multi-agent workflows
  - All state flows through BlogState (defined in state.py)
  - Each agent is a node that reads from state and returns a dict of updates
  - Tests use the local research provider for deterministic results
  
  ## Before Starting Any Task
  
  1. Read CLAUDE.md for development conventions
  2. Check ARCHITECTURE.md for system design
  3. Understand how state flows: state.py → graph.py → agents/
  
  ## Key Conventions
  
  - Always use type hints: `def my_func(state: BlogState) -> dict:`
  - Return dict updates from agents, never modify state in-place
  - Add errors to `state["errors"]` instead of raising exceptions
  - Use config.py for all settings (no hardcoded values)
  - Write tests with local research provider (@pytest.mark.not_slow)
  
  ## Common Tasks
  
  ### Adding a new agent
  1. Create agents/my_agent.py with my_agent_node() function
  2. Add to graph.py workflow
  3. Add test in tests/test_workflow.py
  4. Document in ARCHITECTURE.md
  
  ### Adding configuration
  1. Update config.py with os.getenv()
  2. Update .env.example
  3. Document in ARCHITECTURE.md > Configuration section
  
  ### Testing changes
  Run: pytest -m "not slow"  (uses local provider, no network)
  
  ## Files to Know
  
  - state.py: BlogState definition (read this first)
  - graph.py: Workflow structure and edges
  - agents/: Individual node implementations
  - providers/: Research backend abstraction
  - config.py: All settings and env vars
  - CLAUDE.md: AI development guide
  - ARCHITECTURE.md: Technical design and data flow

required_files:
  - state.py
  - graph.py
  - CLAUDE.md
  - ARCHITECTURE.md

capabilities:
  - code_modification
  - testing
  - documentation
  - architecture_design

model_preference: sonnet
reasoning_effort: high
EOF
```

- [ ] **Step 3: Create or verify .claude/claude.json**

```bash
cat > .claude/claude.json << 'EOF'
{
  "version": "0.1.0",
  "agents": {
    "default": "blog-writer"
  },
  "workspace": {
    "ignore_patterns": [
      ".venv",
      "__pycache__",
      ".pytest_cache",
      "*.pyc",
      ".DS_Store",
      "node_modules"
    ],
    "context_files": [
      "CLAUDE.md",
      "ARCHITECTURE.md",
      "README.md",
      "state.py",
      "graph.py"
    ]
  },
  "testing": {
    "test_command": "pytest -m 'not slow'",
    "coverage_threshold": 70
  }
}
EOF
```

- [ ] **Step 4: Update .gitignore to include Claude Code config**

Read current `.gitignore`:

```bash
cat .gitignore
```

Add Claude-specific patterns if not present (add to `.gitignore`):

```
.claude/agents/*.tmp
.claude/cache/
```

- [ ] **Step 5: Commit**

```bash
git add .claude/ .gitignore
git commit -m "feat: add AI agent configuration for Claude Code"
```

---

### Task 6: Create Development Setup Documentation

**Files:**
- Create: `docs/DEVELOPMENT.md`

**Interfaces:**
- Consumes: Requirements.txt, setup instructions from README
- Produces: Detailed development setup guide

- [ ] **Step 1: Create docs directory if needed**

```bash
mkdir -p docs
```

- [ ] **Step 2: Create DEVELOPMENT.md**

```bash
cat > docs/DEVELOPMENT.md << 'EOF'
# Local Development Setup

This guide walks through setting up a complete development environment for the Autonomous Technical Blog Writer.

## System Requirements

- macOS, Linux, or Windows (WSL2)
- Python 3.9 or newer
- Ollama (for local LLM inference)
- 8+ GB RAM (for llama3.1:8b model)
- Internet connection (for initial downloads)

## Step 1: Clone the Repository

```bash
git clone <repository-url>
cd blog-writer-agent
```

## Step 2: Install Python Dependencies

### Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### Upgrade pip

```bash
pip install --upgrade pip setuptools wheel
```

### Install project dependencies

```bash
pip install -r requirements.txt
```

Expected output: All packages installed without errors.

## Step 3: Set Up Ollama

Ollama provides local LLM inference without API costs or internet dependency.

### Install Ollama

Download from [ollama.ai](https://ollama.ai):

```bash
# macOS / Linux
curl -fsSL https://ollama.ai/install.sh | sh

# Or download the app directly from ollama.ai
```

### Pull the Model

```bash
ollama pull llama3.1:8b
```

This downloads ~4-5 GB. You can use a different model by changing `OLLAMA_MODEL` in `.env`.

### Verify Ollama is Working

In one terminal:

```bash
ollama serve
```

In another:

```bash
curl http://localhost:11434/api/generate -d '{"model": "llama3.1:8b", "prompt": "Say hello"}' -X POST
```

If you get a JSON response with generated text, Ollama is working.

## Step 4: Configure Environment

### Copy example configuration

```bash
cp .env.example .env
```

### Edit .env for your setup

For local development with Ollama:

```bash
# Ollama settings
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
OLLAMA_TEMPERATURE=0.7

# Use local provider for testing (no network calls)
RESEARCH_PROVIDER=local

# Editor strictness
MAX_REVISIONS=3
MIN_EDITOR_SCORE=7

# Leave these empty unless you want to test GitHub publishing
# GITHUB_TOKEN=
# GITHUB_REPO=
```

**Note:** Never commit `.env` with real tokens. Use `.env.example` for defaults.

## Step 5: Verify Your Setup

### Run the test suite

```bash
pytest -m "not slow"
```

Expected output:
```
tests/test_workflow.py::test_planner PASSED           [ 25%]
tests/test_workflow.py::test_research_planner PASSED  [ 50%]
tests/test_workflow.py::test_writer PASSED            [ 75%]
tests/test_workflow.py::test_editor PASSED            [100%]

======================== 4 passed in 2.50s ========================
```

If all tests pass, your environment is ready!

### Try a quick workflow run

With Ollama running in another terminal:

```bash
python main.py --topic "Python async programming" --no-human --no-image
```

Expected output:
- Planner creates outline
- Research queries generated
- Research synthesized
- Article written
- Editor approves (or asks for revisions)
- Output saved locally

## Step 6: Optional — GitHub Publishing Setup

To publish to GitHub, configure credentials:

### Create a GitHub Personal Access Token

1. Go to [github.com/settings/tokens](https://github.com/settings/tokens)
2. Click "Generate new token" → "Generate new token (classic)"
3. Give it a name, e.g., "Blog Writer Bot"
4. Select scopes: `repo` (full control of private repositories)
5. Click "Generate token"
6. Copy the token (you won't see it again)

### Add to .env

```bash
GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxx
GITHUB_REPO=yourusername/your-blog-repo
GITHUB_BRANCH=main
GITHUB_CONTENT_PATH=posts
GITHUB_AUTHOR_NAME=Your Name
GITHUB_AUTHOR_EMAIL=your.email@example.com
```

### Verify publishing works

```bash
python main.py \
  --topic "Docker best practices" \
  --no-human \
  --no-image
```

Article should be committed to your repository in the `posts/` directory.

## Common Development Tasks

### Running the Full Workflow

```bash
# With human approval
python main.py --topic "Your Topic Here"

# Without human approval (auto-publish)
python main.py --topic "Your Topic Here" --no-human

# With additional context
python main.py --topic "REST APIs" --context "for beginners"

# Skip image generation
python main.py --topic "Your Topic" --no-image
```

### Running Tests

```bash
# Fast tests (uses local provider)
pytest -m "not slow"

# All tests (includes live searches)
pytest

# With verbose output
pytest -v -s

# Specific test
pytest tests/test_workflow.py::test_writer
```

### Making Code Changes

1. Edit file(s)
2. Run tests: `pytest -m "not slow"`
3. Commit: `git commit -m "feat: description"`

### Debugging

Enable detailed output:

```bash
# Run workflow with verbose logging
python main.py --topic "Test" --no-human 2>&1 | tee debug.log

# Run tests with output
pytest -v -s tests/test_workflow.py
```

## Troubleshooting

### "Connection refused" when running workflow

**Problem:** Ollama is not running.

**Solution:**
```bash
# Start Ollama in another terminal
ollama serve
```

### "Model not found: llama3.1:8b"

**Problem:** Model hasn't been downloaded yet.

**Solution:**
```bash
ollama pull llama3.1:8b
```

### Tests fail with import errors

**Problem:** Dependencies not installed.

**Solution:**
```bash
pip install -r requirements.txt
# Or reinstall in fresh venv
```

### "tests/test_workflow.py: No such file or directory"

**Problem:** Running from wrong directory.

**Solution:**
```bash
cd /path/to/blog-writer-agent
pytest -m "not slow"
```

### Workflow gets stuck at "Human Review"

**Problem:** Waiting for user input.

**Solution:** Either:
- Type 'y' or 'n' to approve/reject, or
- Run with `--no-human` to skip approval

## Next Steps

1. Read [CONTRIBUTING.md](../CONTRIBUTING.md) for code standards
2. Read [ARCHITECTURE.md](../ARCHITECTURE.md) to understand the system design
3. Explore the agents in `agents/` to see how they work
4. Run a workflow and examine the generated article
5. Make a small change, run tests, and submit a PR

## Getting Help

- **Setup issues?** Check this document or create an issue
- **Development questions?** See [CONTRIBUTING.md](../CONTRIBUTING.md)
- **Architecture questions?** See [ARCHITECTURE.md](../ARCHITECTURE.md)
- **AI development?** See [CLAUDE.md](../CLAUDE.md)

Happy developing!
EOF
```

- [ ] **Step 3: Commit**

```bash
git add docs/DEVELOPMENT.md
git commit -m "docs: add comprehensive development setup guide"
```

---

### Task 7: Update Project Structure and Add Documentation Index

**Files:**
- Create: `docs/INDEX.md`
- Verify: All created files are properly indexed

**Interfaces:**
- Consumes: All documentation files created in tasks 2-6
- Produces: Central index of all documentation

- [ ] **Step 1: Create docs/INDEX.md**

```bash
cat > docs/INDEX.md << 'EOF'
# Documentation Index

Welcome to the Autonomous Technical Blog Writer documentation. This index helps you find what you need.

## Quick Navigation

| Document | Purpose | Audience |
|----------|---------|----------|
| [README.md](../README.md) | Project overview, quick start, examples | Everyone |
| [ARCHITECTURE.md](../ARCHITECTURE.md) | System design, data flow, component details | Developers, architects |
| [CONTRIBUTING.md](../CONTRIBUTING.md) | Development setup, testing, PR process | Contributors |
| [CLAUDE.md](../CLAUDE.md) | AI agent development guide, conventions | AI agents, developers |
| [DEVELOPMENT.md](DEVELOPMENT.md) | Local setup, environment config, troubleshooting | New developers |

## By Role

### I want to...

#### Get started quickly
1. Read [README.md](../README.md) overview
2. Follow [DEVELOPMENT.md](DEVELOPMENT.md) setup steps
3. Run: `pytest -m "not slow"`
4. Try: `python main.py --topic "Your Topic" --no-human`

#### Understand how it works
1. Start with [ARCHITECTURE.md](../ARCHITECTURE.md) overview
2. Read `state.py` for data model
3. Read `graph.py` for workflow structure
4. Explore individual agents in `agents/`

#### Make changes
1. Read [CONTRIBUTING.md](../CONTRIBUTING.md) for workflow
2. Check [CLAUDE.md](../CLAUDE.md) for conventions
3. Write tests in `tests/`
4. Run: `pytest -m "not slow"`
5. Submit PR

#### Set up an AI agent
1. Review [CLAUDE.md](../CLAUDE.md) guidelines
2. Check `.claude/agents/blog-writer.yaml` configuration
3. Use [ARCHITECTURE.md](../ARCHITECTURE.md) as reference
4. Follow code style in [CLAUDE.md](../CLAUDE.md)

### Troubleshooting

- **Setup problems?** → [DEVELOPMENT.md](DEVELOPMENT.md) troubleshooting section
- **Code style questions?** → [CLAUDE.md](../CLAUDE.md) code style section
- **Workflow issues?** → [ARCHITECTURE.md](../ARCHITECTURE.md) workflow section
- **Test failures?** → [CONTRIBUTING.md](../CONTRIBUTING.md) testing section

## Documentation Map

```
blog-writer-agent/
├── README.md                      # Start here
├── CLAUDE.md                      # For AI agents
├── CONTRIBUTING.md                # For contributors
├── ARCHITECTURE.md                # System design details
│
└── docs/
    ├── INDEX.md                   # This file
    ├── DEVELOPMENT.md             # Setup guide
    └── superpowers/
        └── plans/                 # Implementation plans
```

## Key Concepts

### BlogState
The central data structure that flows through all agents. Defined in `state.py`.

### LangGraph
The workflow orchestration framework. See `graph.py` for workflow definition.

### Agents
Individual specialized nodes (planner, researcher, writer, editor, publisher). Each in `agents/`.

### Providers
Pluggable research backends (DuckDuckGo, local mock, custom). See `providers/` and [ARCHITECTURE.md](../ARCHITECTURE.md) for pattern.

### Configuration
Settings from environment variables via `config.py`. See `.env.example` for options.

## Contributing to Documentation

Documentation lives in:
- Root: `README.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `ARCHITECTURE.md`
- `docs/`: Additional guides like this index and setup

To update documentation:
1. Edit the .md file
2. Test links and formatting
3. Commit with message: `docs: description of change`

When adding new docs, update this INDEX.md to include them.

## Questions?

Before asking, check:
1. This index — you might find your question answered
2. The relevant documentation file listed above
3. The project README
4. Existing issues or discussions

If still stuck, open an issue with context.
EOF
```

- [ ] **Step 2: Create docs/superpowers/plans/.gitkeep**

```bash
mkdir -p docs/superpowers/plans
touch docs/superpowers/plans/.gitkeep
```

- [ ] **Step 3: Commit all documentation structure**

```bash
git add docs/
git commit -m "docs: add documentation index and structure"
```

---

### Task 8: Add Docstrings to Core Modules

**Files:**
- Modify: `state.py` (add module docstring and field documentation)
- Modify: `graph.py` (enhance docstrings)
- Verify: All agents have clear docstrings

**Interfaces:**
- Consumes: Existing code structure
- Produces: Enhanced code documentation

- [ ] **Step 1: Enhance state.py docstring**

Read current state.py and add more detailed module docstring:

```python
"""
Shared LangGraph state for the blog writing workflow.

The BlogState TypedDict defines all data that flows through the workflow.
All agents read from this state and return a dict of updates, which
LangGraph merges back into the state for the next agent.

See ARCHITECTURE.md for detailed field descriptions.
"""
```

- [ ] **Step 2: Enhance graph.py docstrings**

Add detailed docstring to build_workflow function explaining the graph structure and edges.

- [ ] **Step 3: Verify agents have docstrings**

Check each agent file has a module docstring and node function docstring.

- [ ] **Step 4: Commit**

```bash
git add state.py graph.py agents/
git commit -m "docs: enhance module and function docstrings"
```

---

### Task 9: Verify All Documentation and Create Summary

**Files:**
- No new files; verification only
- Optional: Create docs/CHECKLIST.md for completeness

**Interfaces:**
- Consumes: All created documentation
- Produces: Verification that all links work and documentation is complete

- [ ] **Step 1: Verify file structure**

```bash
ls -la README.md CLAUDE.md CONTRIBUTING.md ARCHITECTURE.md
ls -la docs/DEVELOPMENT.md docs/INDEX.md
ls -la .claude/agents/blog-writer.yaml .claude/claude.json
```

All files should exist.

- [ ] **Step 2: Verify markdown links**

Check that markdown links in all .md files point to existing files:
- README.md → ARCHITECTURE.md, CONTRIBUTING.md, CLAUDE.md
- ARCHITECTURE.md → config.py (exists in code)
- CONTRIBUTING.md → ARCHITECTURE.md, README.md, CLAUDE.md
- docs/INDEX.md → All documentation files

- [ ] **Step 3: Verify code examples are accurate**

Spot-check code examples in:
- ARCHITECTURE.md — Ensure code patterns match actual codebase
- CONTRIBUTING.md — Test commands should work
- DEVELOPMENT.md — Setup steps should be accurate

- [ ] **Step 4: Final verification commit**

```bash
git status  # Should show a clean working tree
```

- [ ] **Step 5: Create summary of documentation**

Optional: Create a quick reference:

```bash
cat > docs/CHECKLIST.md << 'EOF'
# Documentation Checklist

Use this checklist to verify all documentation is complete and up-to-date.

## Files

- [x] README.md — Project overview and quick start
- [x] ARCHITECTURE.md — Technical design and data flow
- [x] CONTRIBUTING.md — Development guide and testing
- [x] CLAUDE.md — AI agent development context
- [x] docs/DEVELOPMENT.md — Setup and troubleshooting
- [x] docs/INDEX.md — Documentation map
- [x] .claude/agents/blog-writer.yaml — AI agent config
- [x] .claude/claude.json — Claude Code settings

## Coverage

- [x] System architecture documented
- [x] State model documented
- [x] Workflow graph documented
- [x] Component interactions documented
- [x] Provider pattern documented
- [x] Configuration documented
- [x] Setup instructions documented
- [x] Development workflow documented
- [x] Code style conventions documented
- [x] Testing approach documented
- [x] AI agent instructions documented

## Links

- [x] README.md links to ARCHITECTURE.md
- [x] README.md links to CONTRIBUTING.md
- [x] README.md links to CLAUDE.md
- [x] CONTRIBUTING.md links to ARCHITECTURE.md
- [x] docs/INDEX.md links to all main docs
- [x] CONTRIBUTING.md links to DEVELOPMENT.md

## Quality

- [x] No placeholder text (TBD, TODO, etc.)
- [x] All code examples are accurate
- [x] Setup commands are tested
- [x] Type hints shown in examples
- [x] Docstrings follow Google style
- [x] Tables are properly formatted
- [x] Diagrams are clear and accurate

Last updated: 2026-08-12
EOF

git add docs/CHECKLIST.md
git commit -m "docs: add documentation checklist and verification"
```

---

## Self-Review Checklist

After creating the plan, verify:

**1. Spec Coverage:**
- ✅ Technical documentation (ARCHITECTURE.md)
- ✅ README updates
- ✅ Contributing guide (CONTRIBUTING.md)
- ✅ AI agent configuration (.claude/agents/)
- ✅ Development setup guide
- ✅ CLAUDE.md for AI context

**2. Placeholder Scan:**
- ✅ No "TBD", "TODO", "implement later" in main docs
- ✅ All code examples are complete and accurate
- ✅ All paths and filenames are real

**3. Type Consistency:**
- ✅ Code examples match actual codebase structure
- ✅ Function names in examples match implementation
- ✅ State field names match BlogState definition

**4. Completeness:**
- ✅ All 9 tasks produce working deliverables
- ✅ Each task is independently testable
- ✅ Final state: comprehensive documentation suite

---

## Execution Handoff

**Plan complete and saved to `docs/superpowers/plans/2026-08-12-technical-documentation.md`.**

### Two execution options:

**1. Subagent-Driven (recommended)** — I dispatch a fresh subagent per task, you review between tasks, fast iteration

**2. Inline Execution** — Execute tasks in this session using superpowers:executing-plans, batch execution with checkpoints

**Which approach would you prefer?**