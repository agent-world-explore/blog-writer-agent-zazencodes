"""Research Agent: executes web research and synthesizes results."""
from providers import get_research_provider
from agents.research_synthesizer import synthesize


def research_node(state: dict) -> dict:
    """Execute web research and synthesize results.

    Args:
        state: Workflow state with required field 'research_queries'.

    Returns:
        Dict with updates: 'research', 'research_key_points', 'research_sources',
        'status'.
    """
    print("\n" + "=" * 55)
    print("🔍 RESEARCH AGENT")
    print("=" * 55)

    queries = state["research_queries"]
    provider = get_research_provider()
    results = provider.search(queries)

    # Synthesize results
    synthesized = synthesize(results)

    return {
        "research": synthesized["research"],
        "research_key_points": synthesized["research_key_points"],
        "research_sources": synthesized["research_sources"],
        "status": "researched"
    }
