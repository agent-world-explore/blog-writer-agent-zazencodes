"""Planner Agent: creates research direction + article outline."""
from utils.ollama_llm import get_llm
from utils.json_parser import safe_json_parse


PLANNER_SYSTEM = """You are a Technical Content Planner.
Given a topic and optional context, produce:
1. A research direction (what specifically needs to be researched)
2. A 5-point article outline (H2-level sections)

Respond ONLY in valid JSON with this exact structure:
{
  "research_direction": "string",
  "outline": ["string", "string", "string", "string", "string"]
}"""


def planner_node(state: dict) -> dict:
    """Plan research direction and article outline.

    Args:
        state: Workflow state with required fields 'topic' and 'context'.

    Returns:
        Dict with updates: 'research_direction', 'outline', 'status'.
    """
    print("\n" + "=" * 55)
    print("📋 PLANNER AGENT")
    print("=" * 55)

    topic = state["topic"]
    context = state.get("context", "")

    llm = get_llm(temperature=0.3)
    prompt = f"Topic: {topic}\nContext: {context}\n\nPlan the article."

    response = llm.invoke([
        ("system", PLANNER_SYSTEM),
        ("human", prompt)
    ])

    # Robust JSON parsing with fallback
    parsed = safe_json_parse(response.content)
    if parsed is None:
        print("   ⚠️  JSON parse failed, using fallback parser...")
        parsed = _fallback_parse(response.content, topic)

    print(f"   Research direction: {parsed.get('research_direction', 'N/A')[:60]}...")
    print(f"   Outline: {parsed.get('outline', [])}")

    return {
        "research_direction": parsed.get("research_direction", f"Research {topic} thoroughly"),
        "outline": parsed.get("outline", _default_outline(topic)),
        "status": "planned"
    }


def _fallback_parse(content: str, topic: str) -> dict:
    """Extract outline from non-JSON output."""
    lines = content.split("\n")
    outline = []
    direction = ""
    for line in lines:
        line = line.strip()
        if line.startswith(("1.", "2.", "3.", "4.", "5.", "-", "*")):
            outline.append(line.lstrip("12345.-* ").strip())
        elif "direction" in line.lower() or "research" in line.lower():
            direction = line.split(":", 1)[-1].strip() if direction == "" else direction
    return {
        "research_direction": direction or f"Research {topic} thoroughly",
        "outline": outline if outline else _default_outline(topic)
    }


def _default_outline(topic: str) -> list:
    return [
        f"Introduction to {topic}",
        "Core Concepts and Architecture",
        "Implementation Best Practices",
        "Common Pitfalls and Solutions",
        "Conclusion and Next Steps"
    ]
