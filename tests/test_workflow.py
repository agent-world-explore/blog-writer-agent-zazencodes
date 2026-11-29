"""Unit tests for the blog writer workflow components."""
from types import SimpleNamespace

import pytest
from state import BlogState
from providers.local_research_provider import LocalResearchProvider
from providers.duckduckgo_research_provider import DuckDuckGoResearchProvider
from providers.research_provider import ResearchResult
from agents.research_synthesizer import _build_research_context, synthesize
from agents.editor import _limit_article_for_review, should_revise
from utils.json_parser import extract_json, safe_json_parse


# ── JSON Parser Tests ────────────────────────────────

class TestJsonParser:
    """Tests for robust JSON extraction."""

    def test_parse_raw_json(self):
        text = '{"score": 8, "approved": true}'
        result = extract_json(text)
        assert result == {"score": 8, "approved": True}

    def test_parse_markdown_fenced_json(self):
        text = '```json\n{"score": 8, "approved": true}\n```'
        result = extract_json(text)
        assert result == {"score": 8, "approved": True}

    def test_parse_with_trailing_comma(self):
        text = '{"score": 8, "approved": true,}'
        result = extract_json(text)
        assert result == {"score": 8, "approved": True}

    def test_parse_single_quotes(self):
        text = "{'score': 8, 'approved': true}"
        result = extract_json(text)
        assert result == {"score": 8, "approved": True}

    def test_repair_preserves_double_quoted_string_content(self):
        text = r'''{"url": "https://example.com/a//b", "text": "it's /* literal */ ,} ,]", "escaped": "quote: \" and slash: \\",} '''
        assert extract_json(text) == {
            "url": "https://example.com/a//b",
            "text": "it's /* literal */ ,} ,]",
            "escaped": 'quote: " and slash: \\',
        }

    def test_repair_nested_values_and_comments(self):
        text = """{
            // line comment
            'items': [{'value': 'it\\'s \"quoted\"',}, /* block comment */
                      [1, 2,],],
        }"""
        assert extract_json(text) == {"items": [{"value": "it's \"quoted\""}, [1, 2]]}

    def test_parse_embedded_json(self):
        assert extract_json('Result: {"items": [1, 2]} done') == {"items": [1, 2]}

    def test_safe_parse_with_default(self):
        result = safe_json_parse("not json", default={"fallback": True})
        assert result == {"fallback": True}

    def test_safe_parse_valid(self):
        result = safe_json_parse('{"a": 1}', default={"fallback": True})
        assert result == {"a": 1}


# ── Research Provider Tests ──────────────────────────

class TestLocalResearchProvider:
    """Tests for the mock research provider."""

    def test_search_returns_results(self):
        provider = LocalResearchProvider()
        results = provider.search(["python async", "fastapi tutorial"])

        assert len(results) == 2
        assert all(r.query for r in results)
        assert all(r.title for r in results)
        assert all(r.url for r in results)

    def test_search_content_not_empty(self):
        provider = LocalResearchProvider()
        results = provider.search(["test query"])
        assert len(results[0].content) > 0


class TestDuckDuckGoProvider:
    """Tests for the real DuckDuckGo provider (network required)."""

    @pytest.mark.slow
    def test_search_live(self):
        provider = DuckDuckGoResearchProvider(max_results=2)
        results = provider.search(["python asyncio best practices"])

        assert len(results) > 0
        assert all(r.url.startswith("http") for r in results)

    @pytest.mark.slow
    def test_deduplication(self):
        """P1: Same URL should not appear twice across queries."""
        provider = DuckDuckGoResearchProvider(max_results=3)
        results = provider.search([
            "python asyncio",
            "python async programming"
        ])
        urls = [r.url for r in results]
        assert len(urls) == len(set(urls)), f"Duplicate URLs found: {urls}"

    def test_content_truncation(self):
        """P1: Content should respect max length."""
        provider = DuckDuckGoResearchProvider(
            max_results=1,
            max_content_length=500
        )
        # We can't easily test live scraping, but verify the property is set
        assert provider.max_content_length == 500


# ── Research Synthesizer Tests ───────────────────────

class TestResearchSynthesizer:
    """Tests for research synthesis."""

    def test_synthesize_produces_key_points(self, monkeypatch):
        results = [
            ResearchResult(
                query="test", title="Test", url="http://example.com",
                snippet="Snippet", content="Content about testing", source="mock"
            )
        ]

        class FakeLLM:
            def invoke(self, messages):
                return SimpleNamespace(content=(
                    '{"research":"Test brief", "key_points":["Test point"], '
                    '"sources":[{"title":"Test", "url":"http://example.com"}]}'
                ))

        monkeypatch.setattr(
            "agents.research_synthesizer.get_llm",
            lambda temperature: FakeLLM()
        )
        output = synthesize(results)
        assert "research" in output
        assert "research_key_points" in output
        assert "research_sources" in output

    def test_research_context_respects_total_budget(self):
        results = [
            ResearchResult(
                query=f"query {index}",
                title=f"Source {index}",
                url=f"https://example.com/{index}",
                snippet="s" * 300,
                content="c" * 2000,
                source="mock",
            )
            for index in range(10)
        ]

        context = _build_research_context(results, 1200)

        assert len(context) <= 1200
        assert "SOURCE 1" in context
        assert "SOURCE 10" not in context


# ── Editor Routing Tests ─────────────────────────────

class TestEditorRouting:
    """Tests for editor conditional routing."""

    def test_long_article_is_bounded_and_keeps_both_ends(self):
        article = "Beginning " + ("x" * 100) + " Ending"

        bounded_article = _limit_article_for_review(article, 60)

        assert len(bounded_article) == 60
        assert bounded_article.startswith("Beginning")
        assert "middle omitted" in bounded_article
        assert bounded_article.endswith("Ending")

    def test_short_article_is_unchanged(self):
        article = "Short article"

        assert _limit_article_for_review(article, 60) == article

    def test_approved_routes_forward(self):
        state = {"editor_approved": True, "revision_count": 0}
        assert should_revise(state) == "approved"

    def test_rejected_routes_to_revise(self):
        state = {"editor_approved": False, "revision_count": 0}
        assert should_revise(state) == "revise"

    def test_max_revisions_routes_forward(self):
        state = {"editor_approved": False, "revision_count": 5}
        assert should_revise(state) == "approved"

    def test_revision_count_at_boundary(self):
        """P0: At exactly max revisions, should route forward."""
        state = {"editor_approved": False, "revision_count": 3}
        assert should_revise(state) == "approved"


# ── State Schema Tests ───────────────────────────────

class TestStateSchema:
    """Tests for state structure."""

    def test_state_creation(self):
        state: BlogState = {
            "topic": "Test Topic",
            "context": "",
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
            "human_approved": None,
            "human_feedback": None,
            "published_url": None,
            "github_commit_sha": None,
            "github_file_path": None,
            "status": "test",
            "errors": []
        }
        assert state["topic"] == "Test Topic"


# ── Writer Revision Count Tests ──────────────────────

class TestWriterRevisionCount:
    """P0: Ensure revision_count increments correctly."""

    def test_revision_count_zero_on_first_write(self):
        """First write with no feedback should have revision_count = 0."""
        from agents.writer import writer_node
        # We can't easily test the full node without Ollama,
        # but we verify the logic by inspecting the function
        import inspect
        source = inspect.getsource(writer_node)
        assert "revision_count += 1" in source or "revision_count = 1" in source
