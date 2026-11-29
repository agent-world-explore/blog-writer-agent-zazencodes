"""Writer Agent: generates the full article draft."""
from utils.ollama_llm import get_llm
from utils.json_parser import safe_json_parse


WRITER_SYSTEM = """You are an Expert Technical Blog Writer.
Write comprehensive, engaging, well-structured Markdown articles.

Rules:
- Start with an H1 title (compelling, click-worthy)
- Use H2 for main sections, H3 for subsections
- Short paragraphs (2-3 sentences max)
- Include code blocks where relevant
- Add bullet lists for scannable content
- Include a "Key Takeaways" section
- End with a conclusion + CTA
- Naturally integrate keywords
- Output ONLY the article in Markdown
"""


def writer_node(state: dict) -> dict:
    """Write or revise the article based on outline and research.

    Args:
        state: Workflow state with required fields 'topic', 'outline', 'research',
               and optional 'editor_feedback' and 'revision_count'.

    Returns:
        Dict with updates: 'article', 'draft', 'title', 'meta_description', 'tags',
        'revision_count', 'status'.
    """
    print("\n" + "=" * 55)
    print("✍️  WRITER AGENT")
    print("=" * 55)

    topic = state["topic"]
    outline = state["outline"]
    research = state["research"]
    key_points = state.get("research_key_points", [])
    feedback = state.get("editor_feedback", "")
    revision_count = state.get("revision_count", 0)

    # ── P0 FIX: Increment revision count when revising ──
    if feedback and revision_count == 0:
        # First revision: editor just rejected, count it
        revision_count = 1
    elif feedback and revision_count > 0:
        # Already been revised before, increment
        revision_count += 1

    if revision_count > 0:
        print(f"   🔄 Revision #{revision_count} based on editor feedback")

    llm = get_llm(temperature=0.7)

    prompt = f"""Topic: {topic}

Outline:
{chr(10).join(f"- {item}" for item in outline)}

Research Brief:
{research}

Key Points to Cover:
{chr(10).join(f"- {p}" for p in key_points)}
"""

    if feedback:
        prompt += f"""\n\nEDITOR FEEDBACK (address these issues):
{feedback}
"""

    prompt += "\n\nWrite the complete article in Markdown:"

    response = llm.invoke([
        ("system", WRITER_SYSTEM),
        ("human", prompt)
    ])

    content = response.content.strip()

    # Extract title from first H1
    title = topic
    for line in content.split("\n"):
        if line.startswith("# "):
            title = line.replace("# ", "").strip()
            break

    # Generate meta description + tags in a single call (P1 optimization)
    meta_llm = get_llm(temperature=0.3)
    meta_prompt = f"""For this article title: "{title}"

Provide ONLY a JSON object with:
- meta_description: 1-sentence SEO description (max 160 chars)
- tags: array of 5 relevant tags

Format:
{{"meta_description": "...", "tags": ["tag1", "tag2", ...]}}"""

    meta_response = meta_llm.invoke([
        ("system", "You output only valid JSON."),
        ("human", meta_prompt)
    ])

    meta_parsed = safe_json_parse(meta_response.content, default={
        "meta_description": f"Learn everything about {title}.",
        "tags": [topic.split()[0], topic.split()[-1], "tutorial", "guide", "tech"]
    })

    meta_description = meta_parsed.get("meta_description", f"Learn about {title}.")[:160]
    tags = meta_parsed.get("tags", [])
    if not tags or not isinstance(tags, list):
        tags = [topic.split()[0], topic.split()[-1], "tutorial"]

    print(f"   Title: {title}")
    print(f"   Words: ~{len(content.split())}")
    print(f"   Tags: {tags}")

    return {
        "article": content,
        "draft": content,
        "title": title,
        "meta_description": meta_description,
        "tags": tags,
        "revision_count": revision_count,  # P0 FIX: pass incremented count
        "status": "written"
    }
