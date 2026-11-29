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

## State Model (BlogState)

`state.py` defines a single `TypedDict`, `BlogState`, that every node reads from and writes back to. There is no per-agent state — everything the system knows about the current article lives in this one object. Fields are grouped below by the phase of the pipeline that produces them.

### Input Fields

| Field | Type | Description |
|---|---|---|
| `topic` | `str` | The blog topic supplied by the caller (CLI `--topic`) |
| `context` | `str` | Optional extra context/audience info (CLI `--context`) |

### Research Phase Outputs

| Field | Type | Description |
|---|---|---|
| `research_direction` | `str` | Produced by the Planner: what specifically should be researched |
| `outline` | `List[str]` | Produced by the Planner: 5 H2-level section headings |
| `research_queries` | `List[str]` | Produced by the Research Planner: 4-6 focused search queries |
| `research` | `str` | Produced by the Research Synthesizer: a clean, synthesized research brief |
| `research_key_points` | `List[str]` | Produced by the Research Synthesizer: 5-8 key technical bullet points |
| `research_sources` | `List[dict]` | Produced by the Research Synthesizer: deduplicated `{"title", "url"}` source records |

### Writing Phase Outputs

| Field | Type | Description |
|---|---|---|
| `article` | `str` | The current article body in Markdown, produced/overwritten by the Writer |
| `draft` | `str` | Mirrors `article` at the moment of writing (kept as a distinct field for potential draft/final separation) |
| `title` | `str` | Extracted from the article's first `# H1` heading |
| `meta_description` | `str` | SEO description, max 160 characters |
| `tags` | `List[str]` | Five tags generated alongside the meta description |

### Editing Phase Outputs

| Field | Type | Description |
|---|---|---|
| `editor_feedback` | `str` | Summary of strengths/weaknesses from the Editor |
| `editor_issues` | `List[str]` | Specific issues to fix, fed back to the Writer on revision |
| `editor_approved` | `bool` | Whether the article passed evaluation |
| `editor_score` | `int` | Overall score, 0-10 |
| `revision_count` | `int` | Number of writer revisions performed so far |

### Publishing Phase Outputs

| Field | Type | Description |
|---|---|---|
| `published_url` | `Optional[str]` | URL (or local `file://` path) of the published article |
| `github_commit_sha` | `Optional[str]` | Commit SHA when published to GitHub |
| `github_file_path` | `Optional[str]` | Path of the committed/saved Markdown file |
| `image_prompt` | `str` | The image-generation prompt produced by the Image Agent |
| `image_local_path` | `Optional[str]` | Local filesystem path of the generated/compressed featured image |
| `image_size_kb` | `Optional[float]` | Final compressed image size in kilobytes |

### Workflow Tracking

| Field | Type | Description |
|---|---|---|
| `status` | `str` | Current pipeline status string (e.g. `"planned"`, `"researched"`, `"written"`, `"edited"`, `"published"`) |
| `errors` | `Annotated[List[str], operator.add]` | Accumulated error messages. The `operator.add` annotation tells LangGraph to **concatenate** lists returned by different nodes instead of overwriting the field |
| `human_approved` | `Optional[bool]` | Set during the human review phase in `main.py` |
| `human_feedback` | `Optional[str]` | Reserved for human review comments |

## Workflow Graph

`graph.py` builds the LangGraph `StateGraph(BlogState)` that drives the automated part of the pipeline — planning, research, writing, and editing. It is important to be precise about what is *inside* the compiled graph versus what is orchestrated *around* it by `main.py`:

- **Inside the compiled `StateGraph`** (`graph.py`): `planner`, `research_planner`, `research`, `writer`, `editor`, plus the conditional edge after `editor`. This is the fully autonomous, checkpointed loop.
- **Outside the graph, orchestrated imperatively by `main.py`**: Human Approval, the Image Agent, and the Publisher. These run only after the graph finishes, are not LangGraph nodes, and are not part of the `MemorySaver`-checkpointed state machine. `research_synthesizer.py` is also outside the graph in this sense — it's a plain function called *from inside* the `research` node, not a node itself.

### Text Diagram

```
User Input (topic, context)
        │
        ▼
┌─────────────────────┐
│  planner              │  agents/planner.py
│  → research_direction,│
│    outline             │
└──────────┬───────────┘
           ▼
┌─────────────────────┐
│  research_planner     │  agents/research_planner.py
│  → research_queries    │
└──────────┬───────────┘
           ▼
┌─────────────────────┐
│  research             │  agents/research.py
│  (calls provider.search│
│   + research_synthesizer.synthesize)
│  → research, research_key_points,
│    research_sources    │
└──────────┬───────────┘
           ▼
┌─────────────────────┐
│  writer               │◄──────────────┐  agents/writer.py
│  → article, draft,     │               │  → title, meta_description, tags,
│    revision_count      │               │    revision_count
└──────────┬───────────┘               │
           ▼                            │
┌─────────────────────┐               │
│  editor               │               │  agents/editor.py
│  → editor_score,       │               │  → editor_approved, editor_feedback,
│    editor_issues        │               │    revision_count (passthrough)
└──────────┬───────────┘               │
           ▼                            │
   route_after_editor()                 │
   (should_revise)                      │
     │              │                   │
  "revise"      "approved"              │
     └──────────────┘                   │
     └────────────────────────────────┘
                    │
                   END (of compiled graph)
                    │
                    ▼  (main.py, not the graph)
        ┌────────────────────┐
        │ Human Approval       │  main.py PHASE 2
        │ → human_approved      │
        └──────────┬──────────┘
                    ▼
        ┌────────────────────┐
        │ Image Agent           │  agents/image_agent.py
        │ → image_prompt,        │
        │   image_local_path,    │
        │   image_size_kb         │
        └──────────┬──────────┘
                    ▼
        ┌────────────────────┐
        │ Publisher              │  agents/publisher.py
        │ → published_url,       │
        │   github_commit_sha,   │
        │   github_file_path      │
        └────────────────────┘
```

### Node Reference

| Node | File | Responsibility | Reads from state | Writes to state |
|---|---|---|---|---|
| Planner | `agents/planner.py` | Produces a research direction and a 5-point outline from the topic | `topic`, `context` | `research_direction`, `outline`, `status` |
| Research Planner | `agents/research_planner.py` | Turns the topic + direction + outline into 4-6 focused search queries | `topic`, `research_direction`, `outline` | `research_queries`, `status` |
| Research | `agents/research.py` | Executes queries via the configured `ResearchProvider`, then calls the Research Synthesizer | `research_queries` | `research`, `research_key_points`, `research_sources`, `status` |
| Research Synthesizer | `agents/research_synthesizer.py` (invoked by `research.py`, not a standalone graph node) | Cleans/deduplicates raw search results into a coherent brief, key points, and sources | raw `ResearchResult` list from the provider | `research`, `research_key_points`, `research_sources` |
| Writer | `agents/writer.py` | Writes (or revises) the full Markdown article, extracts the title, and generates meta description + tags | `topic`, `outline`, `research`, `research_key_points`, `editor_feedback`, `revision_count` | `article`, `draft`, `title`, `meta_description`, `tags`, `revision_count`, `status` |
| Editor | `agents/editor.py` | Scores the article 0-10 on accuracy, structure, clarity, completeness, engagement; checks outline coverage | `article`, `outline`, `research`, `revision_count` | `editor_score`, `editor_approved`, `editor_feedback`, `editor_issues`, `revision_count`, `status` |
| Conditional Router | `route_after_editor()` in `graph.py`, delegating to `should_revise()` in `agents/editor.py` | Decides whether to loop back to the Writer or end the graph | `editor_approved`, `revision_count` | (routing only, no state write) |
| Human Approval | `main.py` (PHASE 2, not in the compiled graph) | Presents the approved article for a human "approve/reject" decision (or auto-approves with `--no-human`) | `editor_approved`, `article`, `title`, `editor_score` | `human_approved` |
| Image Agent | `agents/image_agent.py`, invoked from `main.py` (PHASE 3) | Generates an image prompt, fetches an image from Pollinations.ai, compresses it, saves it locally | `title`, `article` | `image_prompt`, `image_local_path`, `image_size_kb` (or `errors` on failure) |
| Publisher | `agents/publisher.py`, invoked from `main.py` (PHASE 4) | Builds the final Markdown file (frontmatter + sources) and commits it (and the image) to GitHub, or saves locally if GitHub isn't configured | `title`, `meta_description`, `tags`, `research_sources`, `article`, `image_local_path` | `published_url`, `github_commit_sha`, `github_file_path`, `status` |

### The Conditional Router

`graph.py` registers a single conditional edge, leaving the `editor` node:

```python
workflow.add_conditional_edges(
    "editor",
    route_after_editor,
    {
        "revise": "writer",
        "approved": END
    }
)
```

`route_after_editor()` simply delegates to `should_revise(state)` in `agents/editor.py`. If `editor_approved` is `False` and the revision budget hasn't been exhausted, the graph routes back to `writer`, closing the feedback loop. Otherwise it routes to `END`, terminating the compiled graph (before Human Approval / Image / Publisher run in `main.py`).

## Writer-Editor Loop

The core quality-control mechanism of the system is the iterative loop between the Writer and Editor nodes:

```
        ┌──────────┐
   ┌───►│  Writer    │
   │    └────┬─────┘
   │         ▼
   │    ┌──────────┐
   │    │  Editor    │
   │    └────┬─────┘
   │         ▼
   │    should_revise()
   │      │        │
   │  "revise"  "approved"
   └───────┘        │
                     ▼
                    END
```

`should_revise()` (in `agents/editor.py`) implements the decision:

```python
def should_revise(state: dict) -> str:
    approved = state.get("editor_approved", False)
    revision_count = state.get("revision_count", 0)
    max_revisions = 3

    if approved:
        return "approved"

    if revision_count >= max_revisions:
        return "approved"   # force-forward even though not approved

    return "revise"
```

Key behaviors:

- If the Editor approves the article (`editor_approved` is `True`), the loop ends immediately.
- If not approved, but the maximum revision budget is exhausted, the workflow is forced forward anyway (`"approved"` is returned even though the article was never actually approved) — this guarantees the graph always terminates rather than looping forever.
- Otherwise, the graph routes back to `writer`, and `agents/writer.py` appends the editor's `editor_feedback` into its next prompt so the revision directly addresses the reported issues.

**Note on configuration:** the brief/config module defines `MAX_REVISIONS` (default `3`) in `config.py`, but `should_revise()` currently hardcodes its own local `max_revisions = 3` rather than importing `MAX_REVISIONS` from `config.py`. The Editor node does import and use `MIN_EDITOR_SCORE` from `config.py` as a fallback threshold (`approved = parsed.get("approved", False) or score >= MIN_EDITOR_SCORE`). This is a real, current discrepancy in the codebase worth being aware of if you change the revision limit via environment variable — updating `MAX_REVISIONS` alone will not currently change loop behavior in `should_revise()`.

## Research Provider Pattern

### Why Providers Are Abstracted

Web research is the one part of the pipeline that (a) depends on external, unreliable network services, (b) is the slowest and most rate-limited step, and (c) is the part you most want to swap out during development and testing. The provider abstraction lets the rest of the system (`research_node`, the synthesizer, the writer) stay completely agnostic to *where* research results came from — they only ever see a normalized `ResearchResult` list.

### The `ResearchProvider` Interface

Defined in `providers/research_provider.py`:

```python
class ResearchResult(BaseModel):
    """Normalized research result, independent of provider."""
    query: str
    title: str
    url: str
    snippet: str
    content: str = ""
    source: str = "unknown"


class ResearchProvider(ABC):
    """Interface for research providers."""

    @abstractmethod
    def search(self, queries: List[str]) -> List[ResearchResult]:
        """Execute research queries and return normalized results."""
        pass
```

Any provider must implement a single method: `search(queries: List[str]) -> List[ResearchResult]`.

### DuckDuckGo Provider

`providers/duckduckgo_research_provider.py` — the default, production provider:

- Uses the `DDGS` client (from the `ddgs` package, falling back to the older `duckduckgo_search` package) to run each query against DuckDuckGo's text search, up to `MAX_SEARCH_RESULTS` results per query.
- For every result URL, fetches the live page over HTTP and scrapes readable article content with **trafilatura** (falling back to a BeautifulSoup-based extraction of `<main>`/`<article>` content if trafilatura is unavailable or returns too little text).
- **Deduplicates** results by URL across all queries in a single run (`seen_urls` set), so the same page found under two different queries is only fetched/kept once.
- **Truncates** scraped content to `MAX_CONTENT_LENGTH` characters per source (default `6000`) to keep the downstream LLM context window bounded, appending `"...[truncated]"` when cut.
- If content scraping fails for a URL, it falls back to using the search-result snippet as content, so downstream nodes still get something.

### Local Provider

`providers/local_research_provider.py`:

- Generates entirely hardcoded/fabricated `ResearchResult` objects from the query strings themselves — no network calls at all.
- Exists purely to support development and testing without burning API credits, waiting on network latency, or depending on DuckDuckGo availability.
- Selected by setting `RESEARCH_PROVIDER=local` in configuration.

### Adding a New Provider

1. Create a new file in `providers/`, e.g. `providers/my_provider.py`.
2. Define a class that inherits from `ResearchProvider` (in `providers/research_provider.py`) and implements `search(self, queries: List[str]) -> List[ResearchResult]`.
3. Register it in the factory function `get_research_provider()` in `providers/__init__.py`, adding a branch keyed on a new `RESEARCH_PROVIDER` value.
4. No other code needs to change — `research_node` in `agents/research.py` only ever calls `provider.search(queries)` against the interface.

## Configuration

All configuration is loaded from environment variables in `config.py` via `python-dotenv`'s `load_dotenv()`. Every setting has a hardcoded default so the app runs out of the box.

### Ollama Settings

| Variable | Default | Description |
|---|---|---|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Base URL of the local Ollama server |
| `OLLAMA_MODEL` | `llama3.1:8b` | Model name used for all LLM calls |
| `OLLAMA_TEMPERATURE` | `0.7` | Default sampling temperature (individual agents override this per call, e.g. Planner uses `0.3`, Writer uses `0.7`) |

### Research Settings

| Variable | Default | Description |
|---|---|---|
| `RESEARCH_PROVIDER` | `duckduckgo` | Which provider `get_research_provider()` returns (`duckduckgo` or `local`) |
| `MAX_SEARCH_RESULTS` | `5` | Max search results fetched per query |
| `MAX_CONTENT_LENGTH` | `6000` | Max characters of scraped content kept per source |

### Editor Settings

| Variable | Default | Description |
|---|---|---|
| `MAX_REVISIONS` | `3` | Intended cap on Writer-Editor loop iterations (see note in the Writer-Editor Loop section — `should_revise()` currently hardcodes its own value instead of reading this) |
| `MIN_EDITOR_SCORE` | `7` | Score threshold used as a fallback approval condition in `agents/editor.py` |
| `MAX_EDITOR_ARTICLE_CHARS` | `16000` | Maximum article characters sent to the editor; longer articles retain their beginning and ending with an omission marker to avoid exceeding the model context window |
| `MAX_RESEARCH_CONTEXT_CHARS` | `12000` | Total source-text budget for the research synthesizer, preventing a large search result set from overflowing a 4096-token context |

### GitHub Settings

| Variable | Default | Description |
|---|---|---|
| `GITHUB_TOKEN` | `""` | Personal access token for the GitHub Contents API. If empty, the Publisher saves output locally instead |
| `GITHUB_REPO` | `""` | Target repository, e.g. `yourusername/your-blog-repo` |
| `GITHUB_BRANCH` | `main` | Branch to commit to |
| `GITHUB_CONTENT_PATH` | `posts` | Directory (relative to repo root) where article Markdown is committed |
| `GITHUB_AUTHOR_NAME` | `Blog Bot` | Committer name used in the GitHub commit |
| `GITHUB_AUTHOR_EMAIL` | `bot@example.com` | Committer email used in the GitHub commit |

### Workflow Settings

| Variable | Default | Description |
|---|---|---|
| `HUMAN_IN_THE_LOOP` | `true` | Whether the human approval step is expected to gate publishing (the CLI flag `--no-human` in `main.py` provides a per-run override of this behavior) |

### Example `.env`

```dotenv
# ── Ollama ─────────────────────────────────────────────
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
OLLAMA_TEMPERATURE=0.7

# ── Research ───────────────────────────────────────────
MAX_SEARCH_RESULTS=5
MAX_CONTENT_LENGTH=6000
RESEARCH_PROVIDER=duckduckgo
# RESEARCH_PROVIDER=local

# ── Editor ─────────────────────────────────────────────
MAX_REVISIONS=3
MIN_EDITOR_SCORE=7

# ── GitHub Publisher (optional — set when ready) ──────
GITHUB_TOKEN=ghp_xxxxxxxx
GITHUB_REPO=yourusername/your-blog-repo
GITHUB_BRANCH=main
GITHUB_CONTENT_PATH=content/posts
GITHUB_AUTHOR_NAME=Blog Bot
GITHUB_AUTHOR_EMAIL=bot@example.com

# ── Workflow ───────────────────────────────────────────
HUMAN_IN_THE_LOOP=true
```

## Component Interactions

### Everything Flows Through `BlogState`

Agents never call each other directly and never share module-level globals. The only communication channel is the shared `BlogState` dict: LangGraph passes the current state into each node function, and merges whatever partial dict the node returns back into the state before invoking the next node. This keeps every agent independently testable — a node is just a pure(ish) function from `dict` to `dict`.

### The Standard Agent Pattern

Every agent (whether a true LangGraph node or one of the `main.py`-orchestrated post-graph steps) follows the same shape: read the fields it needs from `state`, compute a result (usually via an LLM call), and return **only the fields it changed** as a dict update — it never returns or mutates the entire state object.

```python
def research_planner_node(state: dict) -> dict:
    """LangGraph node: generate focused research queries."""
    topic = state["topic"]
    direction = state["research_direction"]
    outline = state["outline"]

    # ... compute queries via LLM ...

    return {
        "research_queries": queries,
        "status": "research_planned"
    }
```

LangGraph (or, for the post-graph phases, `main.py`'s manual `final_state.update(...)` calls) is responsible for merging this partial update into the running `BlogState`. Fields not present in the returned dict are left untouched — except `errors`, which is annotated `Annotated[List[str], operator.add]` in `state.py`, so any `errors` list returned by a node is *appended* to the existing list rather than overwriting it.

### Error Handling: Append, Don't Raise

Agents that can fail on external calls (chiefly the Image Agent's Pollinations.ai fetch, and the Publisher's GitHub API calls) catch their own exceptions and return an `errors` update rather than letting the exception propagate and crash the workflow:

```python
except Exception as e:
    print(f"   ❌ Image generation failed: {e}")
    return {
        "image_prompt": image_prompt if 'image_prompt' in locals() else "",
        "image_local_path": None,
        "image_size_kb": None,
        "errors": [f"Image generation failed: {e}"]
    }
```

This means a failure in image generation or publishing doesn't lose the already-approved article — it degrades gracefully (e.g. the Publisher falls back to saving the Markdown file locally when the GitHub API call fails or GitHub isn't configured) and simply records what went wrong in `state["errors"]` for later inspection, instead of raising and aborting the whole run.

## Robust JSON Parsing

### Why This Needs to Be Robust

Several agents (the Planner, Research Planner, Research Synthesizer, Writer's meta-description step, and the Editor) prompt the LLM to "respond ONLY in valid JSON," but LLMs are not guaranteed to comply — they may wrap JSON in Markdown code fences, add commentary before/after the JSON, use trailing commas or single quotes, or occasionally return malformed JSON entirely. A single unhandled `json.JSONDecodeError` in any of these agents would crash the whole workflow. `utils/json_parser.py` exists to make JSON extraction resilient to all of this.

### The Four-Layer Fallback Approach

`extract_json()` tries, in order:

1. **Raw parse** — attempt `json.loads(text)` directly, for the common case where the model actually returned clean JSON.
2. **Markdown-fence extraction** — regex out a JSON object/array from ```` ```json { ... } ``` ```` code fences or inline `` `{...}` `` backticks, then parse that.
3. **Bare brace/bracket extraction** — if there's no fence, regex for the first `{...}` or `[...]` block anywhere in the text and try parsing just that.
4. **Common-error repair** — as a last resort, `_fix_common_json_errors()` recognizes quoted strings and escaped characters while removing trailing commas and `//` and `/* */` comments outside strings. It converts single-quoted strings to JSON strings without changing their content, then parses the repaired text. This convenience is not a general JSON5 parser; ambiguous unescaped apostrophes in single-quoted strings cannot be reliably inferred. Repair applies to the whole input, not malformed JSON embedded in prose or fences.

If all four layers fail, `extract_json()` returns `None`. The wrapper `safe_json_parse(text, default=None)` returns that `default` value instead of `None` (or `None` if no default was supplied), guaranteeing callers never have to handle an exception — only a possibly-`None`/possibly-default result.

### Where It's Used

- `agents/planner.py` — parses the `{research_direction, outline}` response; falls back to a line-based heuristic parser and a hardcoded default outline if parsing fails.
- `agents/research_planner.py` — parses the `{queries}` response; falls back to a hardcoded set of generic queries.
- `agents/research_synthesizer.py` — parses the `{research, key_points, sources}` response; falls back to an empty dict and then applies field-by-field defaults.
- `agents/writer.py` — parses the `{meta_description, tags}` response for the title metadata step; falls back to a generated default via the `default=` parameter of `safe_json_parse`.
- `agents/editor.py` — parses the `{overall_score, approved, feedback, issues, missing_sections}` evaluation; falls back to an auto-approved, neutral evaluation if parsing fails, so a parsing failure never silently blocks the pipeline.
