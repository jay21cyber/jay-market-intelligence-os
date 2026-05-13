"""Analyze causal transmission chains: 1st/2nd/3rd/4th order effects."""
from typing import Dict, Any, List


class CausalTransmissionAnalyzer:
    """Map how news/events flow through markets."""

    # Sector-to-sector relationships for transmission chains
    TRANSMISSION_MAP = {
        "crude_oil": {
            "direct": ["RELIANCE", "BPCL", "HPCL", "IOC"],
            "indirect": ["ASIANPAINT", "MARUTI", "TATAMOTORS"],
            "macro": "inflation, current account deficit",
        },
        "steel_prices": {
            "direct": ["TATASTEEL", "JSWSTEEL", "SAIL"],
            "indirect": ["MARUTI", "TATAMOTORS", "LT"],
            "macro": "construction activity, capex cycle",
        },
        "usd_inr": {
            "direct": ["TCS", "INFY", "WIPRO", "SUNPHARMA"],
            "indirect": ["RELIANCE", "ONGC"],
            "macro": "FII flows, current account",
        },
        "interest_rates": {
            "direct": ["HDFCBANK", "ICICIBANK", "BAJFINANCE"],
            "indirect": ["MARUTI", "BHARTIARTL"],
            "macro": "credit growth, consumption",
        },
        "gold_prices": {
            "direct": ["Jewellery companies"],
            "indirect": ["CAD impact"],
            "macro": "inflation expectations",
        },
        "rbi_policy": {
            "direct": ["Financial sector"],
            "indirect": ["All corporates via credit availability"],
            "macro": "Growth, inflation expectations",
        },
    }

    SECTOR_RELATIONSHIPS = {
        "autos": {
            "suppliers": ["steel", "aluminum", "rubber", "chemicals"],
            "customers": ["consumers", "fleet operators"],
            "macro_drivers": ["crude", "interest_rates", "rural income"],
        },
        "financials": {
            "suppliers": ["none"],
            "customers": ["all sectors"],
            "macro_drivers": ["interest_rates", "gdp_growth", "inflation"],
        },
        "tech": {
            "suppliers": ["hardware"],
            "customers": ["bfsi", "healthcare", "energy", "retail"],
            "macro_drivers": ["usd_inr", "client_spending", "credit_cycle"],
        },
        "energy": {
            "suppliers": ["drilling", "equipment"],
            "customers": ["power", "industry", "transport"],
            "macro_drivers": ["crude", "demand_growth", "policy"],
        },
        "cement": {
            "suppliers": ["coal", "fuel"],
            "customers": ["infrastructure", "housing"],
            "macro_drivers": ["capex_cycle", "housing_starts", "coal_prices"],
        },
    }

    def __init__(self):
        self.chains = []

    def analyze(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze causal transmission for a single item."""
        chain = {
            "source_item": {
                "title": item.get("title", ""),
                "company": item.get("company", ""),
                "ticker": item.get("ticker", ""),
                "type": item.get("type", ""),
            },
            "transmission_chain": {
                "order_1": self._order_1(item),
                "order_2": self._order_2(item),
                "order_3": self._order_3(item),
                "order_4": self._order_4(item),
            },
            "affected_sectors": self._get_affected_sectors(item),
            "affected_stocks": self._get_affected_stocks(item),
            "probability": self._estimate_probability(item),
            "what_is_priced_in": self._what_is_priced_in(item),
            "what_may_be_underpriced": self._what_may_be_underpriced(item),
            "confirmation_data": self._confirmation_data(item),
        }

        return chain

    @staticmethod
    def _order_1(item: Dict[str, Any]) -> str:
        """First-order effect: direct P&L impact on the named entity."""
        item_type = item.get("type", "")

        if item_type == "filing":
            filing_type = item.get("filing_type", "")
            company = item.get("company", "")

            if "guidance" in filing_type.lower():
                return f"{company}'s revenue/margin guidance revised; direct EPS impact"
            elif "acquisition" in filing_type.lower():
                return f"{company} acquiring asset; capex/earnings per share impact"
            elif "management" in filing_type.lower():
                return f"{company} management change; execution risk/opportunity"
            else:
                return f"Direct P&L impact on {company} from {filing_type}"

        elif item_type == "news":
            title = item.get("title", "")
            company = item.get("company", "")

            if "earnings" in title.lower():
                return f"{company} earnings beat/miss; EPS impact"
            elif "order" in title.lower():
                return f"{company} wins/loses order; revenue growth impact"
            else:
                return f"Direct P&L impact on {company}"

        return "Direct P&L impact on named entity"

    @staticmethod
    def _order_2(item: Dict[str, Any]) -> str:
        """Second-order: flow-through to peers, suppliers, customers."""
        company = item.get("company", "")

        # Placeholder logic; in production, use coverage database
        return f"Peers of {company} face similar headwinds/tailwinds; supplier/customer dynamics shift"

    @staticmethod
    def _order_3(item: Dict[str, Any]) -> str:
        """Third-order: sector-level narrative shift."""
        item_type = item.get("type", "")

        if item_type == "filing":
            return "Sector demand/supply dynamics shift; thesis validation/invalidation"
        elif item_type == "news":
            return "Sector growth narrative revised; rotation signals"
        else:
            return "Sector structural change"

    @staticmethod
    def _order_4(item: Dict[str, Any]) -> str:
        """Fourth-order: macro implications."""
        return "FX/rates/commodity complex implications; broader market positioning impact"

    @staticmethod
    def _get_affected_sectors(item: Dict[str, Any]) -> List[str]:
        """Identify sectors affected by this item."""
        title = item.get("title", "").lower()
        company = item.get("company", "").lower()

        affected = []

        # Simple keyword matching; would be more sophisticated in production
        if any(x in title + company for x in ["auto", "maruti", "tata motors", "mahindra"]):
            affected.append("Autos")
        if any(x in title + company for x in ["bank", "nbfc", "finance", "reliance", "hdfc"]):
            affected.append("Financials")
        if any(x in title + company for x in ["cement", "ultra", "ambuja", "jk cement"]):
            affected.append("Cement")
        if any(
            x in title + company for x in ["steel", "tatasteel", "jsw", "metals", "copper", "aluminum"]
        ):
            affected.append("Metals & Mining")
        if any(x in title + company for x in ["it", "tcs", "infy", "tech", "software"]):
            affected.append("Technology")

        return affected if affected else ["Cross-sector"]

    @staticmethod
    def _get_affected_stocks(item: Dict[str, Any]) -> List[str]:
        """List specific stocks affected."""
        company = item.get("company", "")
        ticker = item.get("ticker", "")

        if ticker:
            return [ticker]
        return []

    @staticmethod
    def _estimate_probability(item: Dict[str, Any]) -> str:
        """Estimate probability of chain playing out."""
        materiality = item.get("materiality", "C")

        if materiality == "A":
            return "HIGH (>80%)"
        elif materiality == "B":
            return "MEDIUM (50-80%)"
        else:
            return "LOW (<50%)"

    @staticmethod
    def _what_is_priced_in(item: Dict[str, Any]) -> str:
        """What is likely already reflected in current prices."""
        materiality = item.get("materiality", "C")

        if materiality == "A":
            return "Major revision to earnings/growth already priced in; stocks may have gapped"
        elif materiality == "B":
            return "Sector-level impacts likely reflected in relative valuations"
        else:
            return "Minimal pricing impact; news likely expected"

    @staticmethod
    def _what_may_be_underpriced(item: Dict[str, Any]) -> str:
        """What may still be underappreciated."""
        return "Follow-on effects on peer/supplier/customer universe; macro second-order effects; execution risk on announced plans"

    @staticmethod
    def _confirmation_data(item: Dict[str, Any]) -> List[str]:
        """What data would confirm or falsify this chain."""
        return [
            "Q-next earnings growth trajectory",
            "Peer company commentary on demand/supply",
            "Management commentary on margin headwinds/tailwinds",
            "Commodity/FX moves consistent with chain",
            "Fund flows into/out of affected sector",
        ]

    def analyze_batch(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze multiple items."""
        chains = [self.analyze(item) for item in items]
        return chains
