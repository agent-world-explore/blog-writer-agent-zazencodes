"""Abstract base for research providers."""
from abc import ABC, abstractmethod
from typing import List
from pydantic import BaseModel


class ResearchResult(BaseModel):
    """Normalized research result, independent of provider."""
    query: str
    title: str
    url: str
    snippet: str
    content: str = ""
    source: str = "unknown"


class ResearchProvider(ABC):
    """Interface for research providers."""

    @abstractmethod
    def search(self, queries: List[str]) -> List[ResearchResult]:
        """Execute research queries and return normalized results."""
        pass