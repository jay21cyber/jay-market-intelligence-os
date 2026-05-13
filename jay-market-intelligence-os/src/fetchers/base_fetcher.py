"""Abstract base class for data fetchers."""
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, List, Any, Optional


class BaseFetcher(ABC):
    """Abstract base for all data fetchers."""

    def __init__(self, name: str, source_url: str):
        self.name = name
        self.source_url = source_url
        self.fetched_at = None
        self.status = "pending"  # pending, success, failure, partial
        self.error = None

    @abstractmethod
    def fetch(self) -> Optional[Dict[str, Any]]:
        """
        Fetch data from source.

        Returns:
            Dict with 'data' key containing fetched content,
            or None if fetch fails.
        """
        pass

    def format_output(self, data: Any) -> Dict[str, Any]:
        """Standardize output format across all fetchers."""
        return {
            "source_name": self.name,
            "source_url": self.source_url,
            "fetched_at": datetime.now().isoformat(),
            "status": self.status,
            "data": data,
            "error": self.error,
        }

    def mark_success(self, data: Any = None) -> Dict[str, Any]:
        """Mark fetch as successful."""
        self.status = "success"
        self.fetched_at = datetime.now()
        self.error = None
        return self.format_output(data)

    def mark_failure(self, error: str) -> Dict[str, Any]:
        """Mark fetch as failed."""
        self.status = "failure"
        self.fetched_at = datetime.now()
        self.error = error
        return self.format_output(None)

    def mark_partial(self, data: Any, warning: str) -> Dict[str, Any]:
        """Mark fetch as partial (incomplete)."""
        self.status = "partial"
        self.fetched_at = datetime.now()
        self.error = f"PARTIAL: {warning}"
        return self.format_output(data)


class DataSourceRegistry:
    """Registry of all data sources and their fetchers."""

    def __init__(self):
        self.fetchers: Dict[str, BaseFetcher] = {}

    def register(self, fetcher: BaseFetcher):
        """Register a fetcher."""
        self.fetchers[fetcher.name] = fetcher

    def fetch_all(self) -> Dict[str, Any]:
        """Execute all registered fetchers."""
        results = {}
        for name, fetcher in self.fetchers.items():
            try:
                result = fetcher.fetch()
                results[name] = result
            except Exception as e:
                results[name] = fetcher.mark_failure(str(e))

        return results

    def fetch_by_tier(self, tier: str) -> Dict[str, Any]:
        """Fetch only sources marked with a tier."""
        # TODO: implement when source registry is loaded with tier info
        pass
