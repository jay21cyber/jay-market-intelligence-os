"""Normalize and deduplicate fetched data."""
from typing import Dict, Any, List
from datetime import datetime
import hashlib


class DataNormalizer:
    """Normalize data from different sources into common format."""

    @staticmethod
    def normalize_filing(filing: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize a filing to standard format."""
        return {
            "type": "filing",
            "source_type": "official",
            "company": filing.get("company", ""),
            "ticker": filing.get("ticker", ""),
            "filing_type": filing.get("filing_type", ""),
            "timestamp": filing.get("timestamp", ""),
            "url": filing.get("url", ""),
            "content": filing.get("content", ""),
        }

    @staticmethod
    def normalize_news(article: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize a news article to standard format."""
        return {
            "type": "news",
            "source_type": "verified",
            "source": article.get("source", ""),
            "title": article.get("title", ""),
            "link": article.get("link", ""),
            "published": article.get("published", ""),
            "summary": article.get("summary", ""),
            "content": article.get("content", ""),
        }

    @staticmethod
    def normalize_market_data(data: Dict[str, Any], data_type: str) -> Dict[str, Any]:
        """Normalize market data (indices, FX, commodities)."""
        return {
            "type": "market_data",
            "source_type": "market",
            "data_type": data_type,  # "indices", "fx", "commodities", etc.
            "timestamp": datetime.now().isoformat(),
            "values": data,
        }


class DataDeduplicator:
    """Detect and remove duplicate items across sources."""

    def __init__(self):
        self.seen_hashes: set = set()

    @staticmethod
    def _hash_item(item: Dict[str, Any]) -> str:
        """Generate hash of item for deduplication."""
        # For news: hash title + publish date
        # For filings: hash company + filing type + date
        # For market data: hash data type + timestamp (hourly)

        if item.get("type") == "news":
            key = f"{item.get('title', '')}{item.get('published', '')}"
        elif item.get("type") == "filing":
            key = f"{item.get('company', '')}{item.get('filing_type', '')}{item.get('timestamp', '')}"
        elif item.get("type") == "market_data":
            # Deduplicate by type only (one set per data type per hour)
            key = f"{item.get('data_type', '')}{item.get('timestamp', '')[:13]}"
        else:
            key = str(item)

        return hashlib.md5(key.encode()).hexdigest()

    def deduplicate(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicates from a list of items."""
        deduplicated = []

        for item in items:
            item_hash = self._hash_item(item)

            if item_hash not in self.seen_hashes:
                deduplicated.append(item)
                self.seen_hashes.add(item_hash)

        return deduplicated


class DataValidator:
    """Validate data quality and completeness."""

    @staticmethod
    def is_valid_filing(filing: Dict[str, Any]) -> bool:
        """Validate filing has required fields."""
        required = ["company", "ticker", "filing_type", "timestamp", "url"]
        return all(filing.get(field) for field in required)

    @staticmethod
    def is_valid_news(article: Dict[str, Any]) -> bool:
        """Validate news article has required fields."""
        required = ["title", "link", "published"]
        return all(article.get(field) for field in required)

    @staticmethod
    def filter_valid_items(
        items: List[Dict[str, Any]], item_type: str
    ) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Separate valid and invalid items."""
        valid = []
        invalid = []

        for item in items:
            if item_type == "filing" and DataValidator.is_valid_filing(item):
                valid.append(item)
            elif item_type == "news" and DataValidator.is_valid_news(item):
                valid.append(item)
            else:
                invalid.append(item)

        return valid, invalid
