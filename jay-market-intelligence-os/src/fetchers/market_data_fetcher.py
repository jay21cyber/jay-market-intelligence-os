"""Fetch market data: indices, FX, rates, commodities."""
import os
import sys
from datetime import datetime
from typing import Optional, Dict, Any

# Try to import requests; handle if not installed
try:
    import requests
except ImportError:
    requests = None

from .base_fetcher import BaseFetcher


class IndicesFetcher(BaseFetcher):
    """Fetch global and India equity indices."""

    def __init__(self):
        super().__init__(
            "Equity Indices",
            "https://www.nseindia.com/ | https://www.bseindia.com/",
        )

    def fetch(self) -> Optional[Dict[str, Any]]:
        """Fetch major indices using public APIs."""
        if requests is None:
            return self.mark_failure("requests library not installed")

        indices = {}

        # NSE NIFTY 50 (via yfinance equivalent approach)
        try:
            # Using a free public endpoint if available
            # NOTE: In production, use yfinance or a paid API
            endpoints = [
                ("NIFTY 50", "^NSEI"),
                ("SENSEX", "^BSESN"),
            ]

            for name, ticker in endpoints:
                # Placeholder: actual implementation would use yfinance
                indices[name] = {
                    "status": "NOT_AVAILABLE_IN_DEMO",
                    "note": "Requires yfinance or paid market data API",
                }

        except Exception as e:
            return self.mark_failure(f"Indices fetch failed: {str(e)}")

        return self.mark_partial(
            indices,
            "Market data APIs require setup; see README for API key configuration",
        )


class FXRatesFetcher(BaseFetcher):
    """Fetch FX rates: USD/INR, DXY, EUR/USD, GBP/USD, etc."""

    def __init__(self):
        super().__init__(
            "FX Rates",
            "https://www.xe.com/ | https://api.exchangerate-api.com/",
        )

    def fetch(self) -> Optional[Dict[str, Any]]:
        """Fetch FX rates from public APIs."""
        fx_data = {}

        try:
            # Free API: exchangerate-api.com (limited calls)
            if requests is None:
                return self.mark_failure("requests library not installed")

            api_url = "https://api.exchangerate-api.com/v4/latest/USD"

            response = requests.get(api_url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                fx_data = {
                    "USD/INR": data["rates"].get("INR"),
                    "EUR/USD": 1 / data["rates"].get("EUR", 1),
                    "GBP/USD": 1 / data["rates"].get("GBP", 1),
                    "USD/CNY": data["rates"].get("CNY"),
                    "fetched_at": datetime.now().isoformat(),
                }
            else:
                return self.mark_failure(f"API returned {response.status_code}")

        except Exception as e:
            return self.mark_failure(f"FX fetch failed: {str(e)}")

        return self.mark_success(fx_data)


class CommoditiesFetcher(BaseFetcher):
    """Fetch commodity prices: crude, gold, copper, natural gas, etc."""

    def __init__(self):
        super().__init__(
            "Commodities",
            "https://www.investing.com/ | https://www.tradingeconomics.com/",
        )

    def fetch(self) -> Optional[Dict[str, Any]]:
        """Fetch commodity prices from public sources."""
        commodities = {}

        try:
            if requests is None:
                return self.mark_failure("requests library not installed")

            # Using exchangerate-api as placeholder; actual implementation needs commodity APIs
            # Common free sources: Investing.com (web scrape), CoinGecko (crypto), etc.

            commodities = {
                "Brent_Crude": {"status": "NOT_AVAILABLE_IN_DEMO"},
                "Gold": {"status": "NOT_AVAILABLE_IN_DEMO"},
                "Copper": {"status": "NOT_AVAILABLE_IN_DEMO"},
                "Natural_Gas": {"status": "NOT_AVAILABLE_IN_DEMO"},
                "note": "Commodity data requires web scraping or paid API",
            }

        except Exception as e:
            return self.mark_failure(f"Commodities fetch failed: {str(e)}")

        return self.mark_partial(
            commodities, "Commodity APIs require setup; see README for configuration"
        )


class InterestRatesFetcher(BaseFetcher):
    """Fetch interest rates: RBI repo, US 10Y, India 10Y, etc."""

    def __init__(self):
        super().__init__(
            "Interest Rates",
            "https://www.rbi.org.in/ | https://www.investing.com/",
        )

    def fetch(self) -> Optional[Dict[str, Any]]:
        """Fetch interest rate data."""
        rates_data = {}

        try:
            rates_data = {
                "RBI_Repo_Rate": {
                    "status": "NOT_AVAILABLE_IN_DEMO",
                    "note": "Check RBI press releases for latest",
                },
                "US_10Y_Yield": {"status": "NOT_AVAILABLE_IN_DEMO"},
                "India_10Y_Yield": {"status": "NOT_AVAILABLE_IN_DEMO"},
            }

        except Exception as e:
            return self.mark_failure(f"Rates fetch failed: {str(e)}")

        return self.mark_partial(
            rates_data,
            "Interest rate data requires financial data APIs; see README for setup",
        )


class MarketDataAggregator:
    """Aggregate all market data fetchers."""

    def __init__(self):
        self.fetchers = [
            IndicesFetcher(),
            FXRatesFetcher(),
            CommoditiesFetcher(),
            InterestRatesFetcher(),
        ]

    def fetch_all(self) -> Dict[str, Any]:
        """Fetch all market data sources."""
        results = {}
        for fetcher in self.fetchers:
            try:
                result = fetcher.fetch()
                results[fetcher.name] = result
            except Exception as e:
                results[fetcher.name] = fetcher.mark_failure(str(e))

        return results
