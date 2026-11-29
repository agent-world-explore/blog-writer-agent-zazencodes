"""Shared LangGraph state for the blog writing workflow.

The BlogState TypedDict defines all data that flows through the workflow.
All agents read from this state and return a dict of updates, which
LangGraph merges back into the state for the next agent.

See ARCHITECTURE.md for detailed field descriptions.

Example:
    All workflow agents follow the same pattern:

    def my_agent(state: BlogState) -> dict:
        # Read from state
        topic = state["topic"]

        # Compute and return updates
        return {"field_name": new_value}
"""
from typing import TypedDict, Annotated, Optional, List
import operator


class BlogState(TypedDict):
    """State that flows through the LangGraph nodes."""

    # ── Inputs ──────────────────────────────────────────
    topic: str
    context: str

    # ── Planner outputs ─────────────────────────────────
    research_direction: str
    outline: List[str]

    # ── Research outputs ────────────────────────────────
    research_queries: List[str]
    research: str
    research_key_points: List[str]
    research_sources: List[dict]

    # ── Writer outputs ──────────────────────────────────
    article: str
    draft: str
    title: str
    meta_description: str
    tags: List[str]

    # ── Editor outputs ──────────────────────────────────
    editor_feedback: str
    editor_issues: List[str]
    editor_approved: bool
    editor_score: int
    revision_count: int

    # ── Image outputs ───────────────────────────────────
    image_prompt: str
    image_local_path: Optional[str]
    image_size_kb: Optional[float]

    # ── Human review ────────────────────────────────────
    human_approved: Optional[bool]
    human_feedback: Optional[str]

    # ── Publisher outputs ───────────────────────────────
    published_url: Optional[str]
    github_commit_sha: Optional[str]
    github_file_path: Optional[str]

    # ── Workflow tracking ───────────────────────────────
    status: str
    errors: Annotated[List[str], operator.add]