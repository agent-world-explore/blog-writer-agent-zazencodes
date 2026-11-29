"""Research Planner: turns topic+direction into focused search queries."""
from utils.ollama_llm import get_llm
from utils.json_parser import safe_json_parse


RESEARCH_PLANNER_SYSTEM = """You are a Research Strategist.
Given a topic and research direction, generate 4–6 specific, focused search queries.
Each query should target a distinct sub-topic or angle.

Respond ONLY in valid JSON:
{
  "queries": ["query 1", "query 2", "query 3", "query 4"]
}"""


def research_planner_node(state: dict) -> dict:
    """Generate focused web search queries for research.

    Args:
        state: Workflow state with required fields 'topic', 'research_direction',
               and 'outline'.

    Returns:
        Dict with updates: 'research_queries', 'status'.
    """
    print("\n" + "=" * 55)
    print("🔬 RESEARCH PLANNER")
    print("=" * 55)

    topic = state["topic"]
    direction = state["research_direction"]
    outline = state["outline"]

    llm = get_llm(temperature=0.4)
    prompt = f"""Topic: {topic}
Research Direction: {direction}
Proposed Outline: {', '.join(outline)}

Generate 4-6 focused web search queries to gather comprehensive research."""

    response = llm.invoke([
        ("system", RESEARCH_PLANNER_SYSTEM),
        ("human", prompt)
    ])

    parsed = safe_json_parse(response.content)
    if parsed is None:
        print("   ⚠️  JSON parse failed, using fallback queries...")
        queries = _fallback_queries(topic)
    else:
        queries = parsed.get("queries", [])

    # Validate: ensure we have 4-6 queries
    if not queries or len(queries) < 3:
        queries = _fallback_queries(topic)

    print(f"   Queries: {queries}")

    return {
        "research_queries": queries,
        "status": "research_planned"
    }


def _fallback_queries(topic: str) -> list:
    return [
        f"{topic} best practices",
        f"{topic} architecture overview",
        f"{topic} common pitfalls",
        f"{topic} performance optimization",
        f"{topic} production deployment"
    ]
