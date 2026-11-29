"""DuckDuckGo-based research provider (no API key required)."""
from typing import List
from bs4 import BeautifulSoup
import httpx
from providers.research_provider import ResearchProvider, ResearchResult
from config import MAX_SEARCH_RESULTS, MAX_CONTENT_LENGTH

# Handle package rename: ddgs is the new name for duckduckgo_search
try:
    from ddgs import DDGS
except ImportError:
    try:
        from duckduckgo_search import DDGS
    except ImportError:
        raise ImportError(
            "No DuckDuckGo search package found. "
            "Run: pip install ddgs"
        )


try:
    import trafilatura
    TRAFILATURA_AVAILABLE = True
except ImportError:
    TRAFILATURA_AVAILABLE = False


class DuckDuckGoResearchProvider(ResearchProvider):
    """
    Real web research using DuckDuckGo search + page scraping.
    No API key needed.
    """

    def __init__(self, max_results: int = None, max_content_length: int = None):
        self.max_results = max_results or MAX_SEARCH_RESULTS
        self.max_content_length = max_content_length or MAX_CONTENT_LENGTH

    def search(self, queries: List[str]) -> List[ResearchResult]:
        """Search DuckDuckGo and scrape page content for each query."""
        all_results = []
        seen_urls = set()

        for query in queries:
            print(f"   🔍 Searching: {query}")
            try:
                ddgs = DDGS()
                search_results = list(ddgs.text(query, max_results=self.max_results))
                print(f"      Found {len(search_results)} raw results")

                if not search_results:
                    print(f"      ⚠️  No results for this query")
                    continue

                for result in search_results:
                    url = result.get("href", "")

                    # Skip duplicate URLs across queries
                    if url in seen_urls or not url.startswith("http"):
                        continue
                    seen_urls.add(url)

                    item = ResearchResult(
                        query=query,
                        title=result.get("title", ""),
                        url=url,
                        snippet=result.get("body", ""),
                        source="duckduckgo"
                    )
                    # Fetch and extract readable content
                    item.content = self._fetch_content(item.url)
                    # Fallback: if scraping failed, use snippet as content
                    if item.content.startswith("[Could not fetch"):
                        item.content = item.snippet + "\n\n[Full page not available]"

                    all_results.append(item)
                    print(f"      ✅ {item.title[:50]}... ({len(item.content)} chars)")
            except Exception as e:
                print(f"      ❌ Search failed for '{query}': {e}")

        print(f"   Total unique results collected: {len(all_results)}\n")
        return all_results

    def _fetch_content(self, url: str) -> str:
        """Fetch and extract readable text from a URL."""
        try:
            headers = {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                )
            }
            response = httpx.get(url, headers=headers, timeout=15, follow_redirects=True)
            response.raise_for_status()

            # Try trafilatura first (much better article extraction)
            if TRAFILATURA_AVAILABLE:
                extracted = trafilatura.extract(
                    response.text,
                    include_comments=False,
                    include_tables=True,
                    deduplicate=True,
                    target_language="en"
                )
                if extracted and len(extracted) > 200:
                    text = extracted
                else:
                    text = self._bs4_extract(response.text)
            else:
                text = self._bs4_extract(response.text)

            # Clean up whitespace
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            text = "\n".join(lines)

            # Truncate to prevent context window overflow
            if len(text) > self.max_content_length:
                text = text[:self.max_content_length] + "\n...[truncated]"

            return text

        except Exception as e:
            return f"[Could not fetch content: {e}]"

    def _bs4_extract(self, html: str) -> str:
        """Fallback extraction using BeautifulSoup."""
        soup = BeautifulSoup(html, "lxml")
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()
        main = (
            soup.find("main") or
            soup.find("article") or
            soup.find("div", class_=lambda x: x and any(k in (x or "").lower() for k in ["content", "article", "post"]))
        )
        return main.get_text(separator="\n", strip=True) if main else soup.get_text(separator="\n", strip=True)
    