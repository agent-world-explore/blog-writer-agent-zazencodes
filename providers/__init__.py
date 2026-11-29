"""Research provider factory."""
from providers.research_provider import ResearchProvider
from providers.local_research_provider import LocalResearchProvider
from providers.duckduckgo_research_provider import DuckDuckGoResearchProvider
from config import RESEARCH_PROVIDER


def get_research_provider() -> ResearchProvider:
    """Factory: return the configured research provider."""
    if RESEARCH_PROVIDER == "local":
        return LocalResearchProvider()
    return DuckDuckGoResearchProvider()
