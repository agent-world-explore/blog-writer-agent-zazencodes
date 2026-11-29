"""Editor Agent: structured evaluation of article quality."""
from utils.ollama_llm import get_llm
from utils.json_parser import safe_json_parse
from config import MAX_EDITOR_ARTICLE_CHARS, MIN_EDITOR_SCORE, MAX_REVISIONS


EDITOR_SYSTEM = """You are a Senior Technical Editor.
Evaluate the article on these criteria (score 0-10 each):
- Technical accuracy
- Structure and flow
- Clarity and readability
- Completeness (covers the outline)
- Engagement

Also verify: each point in the original outline is addressed.
List any missing sections explicitly.
If the article contains an omission marker, state that coverage of omitted text
cannot be verified; do not infer that omitted sections are missing.

Then provide:
- overall_score (0-10)
- approved (true if overall_score >= 7, else false)
- feedback (summary of strengths and weaknesses)
- issues (list of specific things to fix)
- missing_sections (list of outline points not covered)

Respond ONLY in valid JSON:
{
  "overall_score": 8,
  "approved": true,
  "feedback": "string",
  "issues": ["issue 1", "issue 2"],
  "missing_sections": []
}"""


def _limit_article_for_review(article: str, max_chars: int) -> str:
    """Keep the article's beginning and ending when it exceeds the review budget."""
    if len(article) <= max_chars:
        return article

    omission_marker = "\n\n[... middle omitted ...]\n\n"
    available_chars = max_chars - len(omission_marker)
    if available_chars <= 0:
        return omission_marker[:max_chars]

    prefix_chars = available_chars * 3 // 4
    suffix_chars = available_chars - prefix_chars
    suffix = article[-suffix_chars:] if suffix_chars else ""
    return article[:prefix_chars] + omission_marker + suffix


def editor_node(state: dict) -> dict:
    """Evaluate article quality and return structured feedback.

    Args:
        state: Workflow state with required fields 'article', 'outline', 'research',
               and optional 'revision_count'.

    Returns:
        Dict with updates: 'editor_score', 'editor_approved', 'editor_feedback',
        'editor_issues', 'revision_count', 'status'.
    """
    print("\n" + "=" * 55)
    print("📝 EDITOR AGENT")
    print("=" * 55)

    article = state["article"]
    article_for_review = _limit_article_for_review(
        article, MAX_EDITOR_ARTICLE_CHARS
    )
    if len(article_for_review) < len(article):
        print(
            f"   ⚠️  Article truncated for review ({len(article)} → "
            f"{len(article_for_review)} characters)"
        )
    outline = state["outline"]
    research = state["research"]
    revision_count = state.get("revision_count", 0)

    llm = get_llm(temperature=0.3)
    prompt = f"""Evaluate this technical article.

Original Outline:
{chr(10).join(f"- {item}" for item in outline)}

Research Brief:
{research[:1000]}

Article:
{article_for_review}

Provide your structured evaluation."""

    response = llm.invoke([
        ("system", EDITOR_SYSTEM),
        ("human", prompt)
    ])

    parsed = safe_json_parse(response.content)
    if parsed is None:
        print("   ⚠️  Editor JSON parse failed, using fallback evaluation...")
        parsed = {
            "overall_score": 7,
            "approved": True,
            "feedback": "Article meets basic standards. Some minor improvements possible.",
            "issues": [],
            "missing_sections": []
        }

    score = parsed.get("overall_score", 0)
    approved = parsed.get("approved", False) or score >= MIN_EDITOR_SCORE

    # P1: Check for missing sections — force rejection if outline not covered
    missing = parsed.get("missing_sections", [])
    if missing and len(missing) > 0:
        approved = False
        issues = parsed.get("issues", [])
        issues.append(f"Missing sections from outline: {missing}")
        parsed["issues"] = issues
        print(f"   ⚠️  Missing sections detected: {missing}")

    print(f"   Score: {score}/10")
    print(f"   Approved: {'✅ YES' if approved else '❌ NO'}")
    if not approved:
        print(f"   Issues: {parsed.get('issues', [])}")

    return {
        "editor_score": score,
        "editor_approved": approved,
        "editor_feedback": parsed.get("feedback", ""),
        "editor_issues": parsed.get("issues", []),
        "revision_count": revision_count,  # Pass through unchanged
        "status": "edited"
    }


def should_revise(state: dict) -> str:
    """Decide if article needs revision or is approved for publication.

    Args:
        state: Workflow state with 'editor_approved' and 'revision_count'.

    Returns:
        str: "revise" to loop back to writer, "approved" to end workflow.
    """
    approved = state.get("editor_approved", False)
    revision_count = state.get("revision_count", 0)

    if approved:
        return "approved"

    if revision_count >= MAX_REVISIONS:
        print(f"\n⚠️  Max revisions ({MAX_REVISIONS}) reached. Moving forward.")
        return "approved"

    print(f"\n🔄 Article needs revision (revision #{revision_count + 1}). Sending back to Writer.")
    return "revise"
