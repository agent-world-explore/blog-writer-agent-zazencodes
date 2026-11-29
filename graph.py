"""LangGraph workflow definition for the autonomous blog writer.

Defines the state machine with 5 primary nodes (planner, research_planner,
research, writer, editor) connected in a sequential pipeline. The editor node
includes conditional routing that loops back to the writer if the article
does not meet quality thresholds.

See state.py for the BlogState definition that flows through these nodes.
"""
from typing import Literal
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from state import BlogState
from agents.planner import planner_node
from agents.research_planner import research_planner_node
from agents.research import research_node
from agents.writer import writer_node
from agents.editor import editor_node, should_revise


def route_after_editor(state: BlogState) -> Literal["revise", "approved"]:
    """Conditional edge after editor evaluation."""
    return should_revise(state)


def build_workflow() -> StateGraph:
    """Build and compile the LangGraph state machine.

    Creates a workflow with 5 nodes (planner, research_planner, research,
    writer, editor) and conditional routing that loops back to writer
    if the editor does not approve the article.

    Returns:
        StateGraph: Compiled workflow with memory checkpointing support.
    """
    workflow = StateGraph(BlogState)

    # ── Register nodes ─────────────────────────────────
    workflow.add_node("planner", planner_node)
    workflow.add_node("research_planner", research_planner_node)
    workflow.add_node("research", research_node)
    workflow.add_node("writer", writer_node)
    workflow.add_node("editor", editor_node)

    # ── Define edges ───────────────────────────────────
    workflow.set_entry_point("planner")
    workflow.add_edge("planner", "research_planner")
    workflow.add_edge("research_planner", "research")
    workflow.add_edge("research", "writer")
    workflow.add_edge("writer", "editor")

    # Editor → Writer loop or END
    workflow.add_conditional_edges(
        "editor",
        route_after_editor,
        {
            "revise": "writer",
            "approved": END
        }
    )

    # ── Compile ────────────────────────────────────────
    checkpointer = MemorySaver()
    app = workflow.compile(checkpointer=checkpointer)

    return app


# Global compiled app
app = build_workflow()
