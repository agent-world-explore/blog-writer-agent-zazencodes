"""Research Synthesizer: cleans and combines raw search results."""
from typing import List
from utils.ollama_llm import get_llm
from utils.json_parser import safe_json_parse
from providers.research_provider import ResearchResult
from config import MAX_RESEARCH_CONTEXT_CHARS


SYNTHESIZER_SYSTEM = """You are a Research Synthesizer.
Given multiple search results, produce:
1. A clean, comprehensive research brief (3-5 paragraphs)
2. A list of key technical points (5-8 bullet points)
3. A deduplicated list of sources

Remove duplication. Combine related findings. Preserve technical accuracy.

Respond ONLY in valid JSON:
{
  "research": "string (the synthesized brief)",
  "key_points": ["point 1", "point 2", ...],
  "sources": [{"title": "...", "url": "..."}, ...]
}"""


def _build_research_context(
    results: List[ResearchResult], max_chars: int
) -> str:
    """Build a bounded prompt while preserving coverage across sources."""
    if max_chars <= 0:
        return ""

    context_parts = []
    remaining_chars = max_chars
    for index, result in enumerate(results, 1):
        header = (
            f"--- SOURCE {index}: {result.title} ({result.url}) ---\n"
            f"Query: {result.query}\n"
            f"Snippet: {result.snippet[:300]}\n"
            "Content: "
        )
        separator_length = 2 if context_parts else 0
        available_content = remaining_chars - len(header) - separator_length
        if available_content <= 0:
            break

        content = result.content[:min(1500, available_content)]
        context_parts.append(f"{header}{content}\n")
        remaining_chars -= len(context_parts[-1]) + separator_length

    return "\n\n".join(context_parts)[:max_chars]


def synthesize(results: List[ResearchResult]) -> dict:
    """Synthesize raw search results into clean research."""
    print("\n" + "=" * 55)
    print("🧪 RESEARCH SYNTHESIZER")
    print("=" * 55)

    context = _build_research_context(results, MAX_RESEARCH_CONTEXT_CHARS)

    llm = get_llm(temperature=0.3)
    prompt = f"Synthesize the following research results:\n\n{context}"

    response = llm.invoke([
        ("system", SYNTHESIZER_SYSTEM),
        ("human", prompt)
    ])

    parsed = safe_json_parse(response.content)
    if parsed is None:
        print("   ⚠️  Synthesizer JSON parse failed, using fallback...")
        parsed = {}

    # ── FIX: Use .get() with fallbacks for ALL keys ──
    research_text = (
        parsed.get("research") or
        parsed.get("brief") or
        parsed.get("summary") or
        parsed.get("content") or
        "Synthesized research based on collected sources."
    )

    key_points = (
        parsed.get("key_points") or
        parsed.get("key_points_to_cover") or
        parsed.get("points") or
        parsed.get("findings") or
        ["Key research finding 1", "Key research finding 2", "Key research finding 3"]
    )

    sources = (
        parsed.get("sources") or
        parsed.get("references") or
        parsed.get("citations") or
        [{"title": r.title, "url": r.url} for r in results[:5]]
    )

    # Ensure sources are dicts with title/url
    clean_sources = []
    for s in sources:
        if isinstance(s, dict):
            clean_sources.append({
                "title": s.get("title", "Unknown Source"),
                "url": s.get("url", "")
            })
        elif isinstance(s, str):
            clean_sources.append({"title": s, "url": ""})

    print(f"   Key points: {len(key_points)}")
    print(f"   Sources: {len(clean_sources)}")

    return {
        "research": research_text,
        "research_key_points": key_points,
        "research_sources": clean_sources,
        "status": "researched"
    }
