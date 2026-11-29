"""Local/fake research provider for development and testing."""
from typing import List
from providers.research_provider import ResearchProvider, ResearchResult


class LocalResearchProvider(ResearchProvider):
    """
    Generates fake research results so you can develop
    without burning API credits or waiting on network calls.
    """

    def search(self, queries: List[str]) -> List[ResearchResult]:
        """Return mock results based on the queries."""
        results = []
        for i, query in enumerate(queries):
            results.append(ResearchResult(
                query=query,
                title=f"Mock Result {i+1} for: {query}",
                url=f"https://example.com/mock-{i}",
                snippet=f"This is a mock snippet for the query '{query}'. "
                        f"It contains some fake but plausible technical content "
                        f"that can be used during development and testing.",
                content=f"# Mock Article: {query}\n\n"
                        f"This is a full mock article body for development. "
                        f"It covers key concepts related to {query} including "
                        f"best practices, common pitfalls, and implementation strategies.",
                source="local_mock"
            ))
        return results
    