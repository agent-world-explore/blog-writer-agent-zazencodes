#!/usr/bin/env python3
"""
Autonomous Technical Blog Writer — Phase 1 (LangGraph + Ollama)

Usage:
    python main.py --topic "Building scalable REST APIs with NestJS"
    python main.py --topic "Docker best practices" --context "for Python developers"
    python main.py --topic "Kubernetes networking" --no-human
"""
import argparse
import uuid
from graph import app
from state import BlogState
from agents.publisher import publisher_node
from agents.image_agent import image_agent


def main():
    parser = argparse.ArgumentParser(
        description="Autonomous AI Blog Writer"
    )
    parser.add_argument(
        "--topic", "-t",
        type=str,
        required=True,
        help="Blog post topic"
    )
    parser.add_argument(
        "--context", "-c",
        type=str,
        default="",
        help="Additional context or audience info"
    )
    parser.add_argument(
        "--no-human",
        action="store_true",
        help="Skip human-in-the-loop approval (auto-publish)"
    )
    parser.add_argument(
        "--no-image",
        action="store_true",
        help="Skip image generation"
    )
    parser.add_argument(
        "--thread-id",
        type=str,
        default=None,
        help="Resume a specific workflow thread"
    )

    args = parser.parse_args()

    thread_id = args.thread_id or str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    # Initial state
    initial_state: BlogState = {
        "topic": args.topic,
        "context": args.context,
        "research_direction": "",
        "outline": [],
        "research_queries": [],
        "research": "",
        "research_key_points": [],
        "research_sources": [],
        "article": "",
        "draft": "",
        "title": "",
        "meta_description": "",
        "tags": [],
        "editor_feedback": "",
        "editor_issues": [],
        "editor_approved": False,
        "editor_score": 0,
        "revision_count": 0,
        "image_prompt": "",
        "image_local_path": None,
        "image_size_kb": None,
        "human_approved": None,
        "human_feedback": None,
        "published_url": None,
        "github_commit_sha": None,
        "github_file_path": None,
        "status": "started",
        "errors": []
    }

    print("\n" + "🚀" * 28)
    print("   AUTONOMOUS TECHNICAL BLOG WRITER")
    print("   LangGraph + Ollama + DuckDuckGo")
    print("🚀" * 28 + "\n")
    print(f"   Topic: {args.topic}")
    print(f"   Thread ID: {thread_id}")
    print(f"   Human-in-the-loop: {'OFF' if args.no_human else 'ON'}")
    print(f"   Image generation: {'OFF' if args.no_image else 'ON'}")
    print()

    # ── PHASE 1: Run AI workflow (Planner → Research → Write → Edit) ──
    print("=" * 55)
    print("🤖 PHASE 1: AI WORKFLOW")
    print("=" * 55 + "\n")

    try:
        for event in app.stream(initial_state, config, stream_mode="values"):
            status = event.get("status", "unknown")
            print(f"   [Workflow status: {status}]")

        # Get final state from graph
        final_state = app.get_state(config).values

    except Exception as e:
        print(f"\n❌ Workflow failed: {e}")
        raise

    # ── PHASE 2: Human Review ──
    print("\n" + "=" * 55)
    print("👤 PHASE 2: HUMAN REVIEW")
    print("=" * 55)

    if not final_state.get("editor_approved", False):
        print("\n❌ Editor did not approve the article.")
        print(f"   Score: {final_state.get('editor_score', 0)}/10")
        print(f"   Issues: {final_state.get('editor_issues', [])}")
        _save_local(final_state)
        print("\n🏁 Workflow ended without publishing.")
        return

    print(f"\n✅ Editor approved! Score: {final_state.get('editor_score', 0)}/10")
    print(f"   Title: {final_state.get('title', 'N/A')}")
    print(f"   Revisions: {final_state.get('revision_count', 0)}")

    # Show article preview
    print("\n--- ARTICLE PREVIEW ---")
    article = final_state.get("article", "")
    print(article[:1000])
    if len(article) > 1000:
        print("\n...[truncated]...")
    print("--- END PREVIEW ---")

    # Human approval decision
    human_approved = args.no_human
    if not args.no_human:
        decision = input("\nApprove for publishing? [y/n]: ").strip().lower()
        human_approved = decision in ("y", "yes")

    if not human_approved:
        print("\n❌ Human rejected the article. Ending workflow.")
        _save_local(final_state)
        return

    print("\n   ✅ Approved.")

    # ── PHASE 3: Image Generation ──
    if not args.no_image:
        print("\n" + "=" * 55)
        print("🎨 PHASE 3: IMAGE GENERATION")
        print("=" * 55)
        image_result = image_agent(final_state)
        final_state.update(image_result)

    # ── PHASE 4: Publish ──
    print("\n" + "=" * 55)
    print("🚀 PHASE 4: PUBLISHING")
    print("=" * 55)

    publish_result = publisher_node(final_state)
    final_state.update(publish_result)

    # ── Summary ──
    print("\n" + "=" * 55)
    print("🏁 WORKFLOW COMPLETE")
    print("=" * 55)
    print(f"   Final status: {final_state.get('status', 'unknown')}")
    print(f"   Title: {final_state.get('title', 'N/A')}")
    print(f"   Editor score: {final_state.get('editor_score', 0)}/10")
    print(f"   Revisions: {final_state.get('revision_count', 0)}")
    if final_state.get("image_size_kb"):
        print(f"   Image: {final_state['image_size_kb']}KB")
    if final_state.get("published_url"):
        print(f"   Published: {final_state['published_url']}")
    if final_state.get("errors"):
        print(f"   Errors: {final_state['errors']}")


def _save_local(state: dict):
    """Save article locally when not publishing."""
    import os
    from datetime import datetime
    title = state.get("title", "untitled").replace(" ", "_").lower()[:40]
    filename = f"draft_{title}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(state.get("article", ""))
    print(f"\n💾 Draft saved to: {os.path.abspath(filename)}")


if __name__ == "__main__":
    main()
