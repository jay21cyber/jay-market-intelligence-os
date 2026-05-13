"""Score data items by materiality: A/B/C/D framework."""
from typing import Dict, Any, List
import re


class MaterialityScorer:
    """Score items by market-moving potential."""

    # Keywords and patterns for each materiality tier
    HIGH_IMPACT_KEYWORDS = [
        "acquisition", "merger", "stake", "block deal", "guidance", "revision",
        "miss", "beat", "surprise", "regulatory order", "sebi", "rbi", "policy",
        "management change", "ceo", "cfo", "promoter", "dividend", "buyback",
        "capex", "restructuring", "divestment", "major order", "contract loss",
    ]

    MEDIUM_IMPACT_KEYWORDS = [
        "earnings", "results", "quarter", "fii", "dii", "capital goods", "cement",
        "steel price", "crude", "margin", "volume", "demand", "supply chain",
        "industry trend", "analyst", "sector", "commodity", "inflation",
    ]

    LOW_IMPACT_KEYWORDS = [
        "investor meeting", "roadshow", "conference", "speech", "commentary",
        "outlook", "expectation", "preview", "watch", "track", "monitor",
    ]

    NOISE_KEYWORDS = [
        "generic", "repeat", "rumor", "chatter", "speculation", "social",
        "retail sentiment", "meme", "leak", "alleged",
    ]

    FILING_TYPE_MATERIALITY = {
        "Board Approval": "A",
        "Earnings Guidance": "A",
        "Management Change": "A",
        "Block Deal": "A",
        "Regulatory Order": "A",
        "Results": "B",
        "AGM": "B",
        "Share Buyback": "A",
        "IPO": "A",
        "Dividend": "B",
        "Shareholding": "C",
        "Investor Meeting": "C",
        "Quarterly Update": "B",
    }

    SOURCE_TIER = {
        "official": "OFFICIAL",
        "verified": "VERIFIED",
        "unverified": "UNVERIFIED",
        "market": "MARKET DATA",
    }

    @classmethod
    def score_item(cls, item: Dict[str, Any]) -> Dict[str, Any]:
        """Score a single item for materiality."""
        materiality = cls._determine_materiality(item)
        source_tier = cls.SOURCE_TIER.get(item.get("source_type", "unverified"), "UNVERIFIED")

        return {
            **item,
            "materiality": materiality,
            "source_tier": source_tier,
            "action": cls._get_action(materiality),
        }

    @classmethod
    def _determine_materiality(cls, item: Dict[str, Any]) -> str:
        """Determine materiality tier."""
        item_type = item.get("type", "")
        source_type = item.get("source_type", "")

        # Filing types have explicit mappings
        if item_type == "filing":
            filing_type = item.get("filing_type", "")
            return cls.FILING_TYPE_MATERIALITY.get(filing_type, "C")

        # Market data is always tier B
        if item_type == "market_data":
            return "B"

        # News: score by keywords
        if item_type == "news":
            title = (item.get("title", "") + " " + item.get("summary", "")).lower()
            content = item.get("content", "").lower()
            text = title + " " + content

            # Check for high impact
            if any(keyword in text for keyword in cls.HIGH_IMPACT_KEYWORDS):
                return "A"

            # Check for noise
            if any(keyword in text for keyword in cls.NOISE_KEYWORDS):
                return "D"

            # Check for medium impact
            if any(keyword in text for keyword in cls.MEDIUM_IMPACT_KEYWORDS):
                return "B"

            # Check for low impact
            if any(keyword in text for keyword in cls.LOW_IMPACT_KEYWORDS):
                return "C"

            # Default
            return "C"

        return "C"

    @classmethod
    def _get_action(cls, materiality: str) -> str:
        """Return action for each materiality tier."""
        actions = {
            "A": "TRADE — High conviction, immediate market impact",
            "B": "MONITOR — Position adjustments, portfolio hedges",
            "C": "CONTEXT — Useful for research, not actionable today",
            "D": "IGNORE — Unless trend repeats",
        }
        return actions.get(materiality, "UNKNOWN")

    @classmethod
    def score_batch(cls, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Score multiple items."""
        scored = [cls.score_item(item) for item in items]

        # Sort by materiality: A > B > C > D
        tier_order = {"A": 0, "B": 1, "C": 2, "D": 3}
        scored.sort(key=lambda x: tier_order.get(x.get("materiality", "D"), 4))

        return scored

    @classmethod
    def group_by_materiality(cls, items: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Group scored items by materiality tier."""
        grouped = {"A": [], "B": [], "C": [], "D": []}

        for item in items:
            tier = item.get("materiality", "D")
            if tier in grouped:
                grouped[tier].append(item)

        return grouped

    @classmethod
    def filter_by_materiality(
        cls, items: List[Dict[str, Any]], min_tier: str = "B"
    ) -> List[Dict[str, Any]]:
        """Filter items by minimum materiality tier."""
        tier_order = {"A": 0, "B": 1, "C": 2, "D": 3}
        min_order = tier_order.get(min_tier, 3)

        return [
            item
            for item in items
            if tier_order.get(item.get("materiality", "D"), 4) <= min_order
        ]
