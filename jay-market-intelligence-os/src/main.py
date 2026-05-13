#!/usr/bin/env python3
"""
Market Intelligence Pipeline Orchestrator.

Daily briefing system:
- Fetches data from multiple sources (filings, news, market data, earnings)
- Processes and scores by materiality
- Analyzes causal transmission chains
- Generates institutional-grade markdown brief
- Caches raw outputs with timestamps
"""

import sys
import json
from datetime import datetime
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from fetchers.market_data_fetcher import MarketDataAggregator
from fetchers.news_fetcher import NewsAggregator
from fetchers.bse_nse_fetcher import ExchangeFetcher
from fetchers.earnings_fetcher import EarningsAggregator

from processors.data_processor import DataNormalizer, DataDeduplicator, DataValidator
from processors.materiality_scorer import MaterialityScorer
from processors.causal_analyzer import CausalTransmissionAnalyzer

from generators.brief_generator import BriefGenerator

from utils.cache import SourceCache, FetchLog
from utils.logger import setup_logger


class MarketIntelligencePipeline:
    """Orchestrate the entire briefing pipeline."""

    def __init__(self, log_level="INFO"):
        self.logger = setup_logger(__name__)
        self.cache = SourceCache()
        self.fetch_log = FetchLog()

        # Initialize fetchers
        self.market_fetcher = MarketDataAggregator()
        self.news_fetcher = NewsAggregator()
        self.exchange_fetcher = ExchangeFetcher()
        self.earnings_fetcher = EarningsAggregator()

        # Initialize processors
        self.normalizer = DataNormalizer()
        self.deduplicator = DataDeduplicator()
        self.scorer = MaterialityScorer()
        self.analyzer = CausalTransmissionAnalyzer()

        # Initialize generator
        self.brief_generator = BriefGenerator()

    def run(self) -> dict:
        """Execute complete pipeline."""
        self.logger.info("=" * 60)
        self.logger.info(f"Starting briefing run at {datetime.now().isoformat()}")
        self.logger.info("=" * 60)

        # Step 1: Fetch all data
        self.logger.info("STEP 1: Fetching data from all sources...")
        raw_data = self._fetch_all()

        # Step 2: Process and normalize
        self.logger.info("STEP 2: Processing and normalizing data...")
        processed_items = self._process_data(raw_data)

        # Step 3: Score materiality
        self.logger.info("STEP 3: Scoring materiality...")
        scored_items = self.scorer.score_batch(processed_items)

        # Step 4: Analyze causal chains
        self.logger.info("STEP 4: Analyzing causal transmission chains...")
        causal_chains = [self.analyzer.analyze(item) for item in scored_items[:5]]

        # Step 5: Generate brief
        self.logger.info("STEP 5: Generating markdown brief...")
        briefing_data = {
            "scored_items": scored_items,
            "market_data": raw_data.get("market_data", {}),
            "filings": [i for i in scored_items if i.get("type") == "filing"],
            "earnings": [i for i in scored_items if "earn" in i.get("title", "").lower()],
            "causal_chains": causal_chains,
            "fetch_log": self.fetch_log.get_summary(),
        }

        brief = self.brief_generator.generate(briefing_data)

        # Step 6: Save outputs
        self.logger.info("STEP 6: Saving outputs...")
        brief_path = self.brief_generator.save(brief)
        self.logger.info(f"Brief saved to: {brief_path}")

        # Return summary
        summary = {
            "timestamp": datetime.now().isoformat(),
            "brief_file": str(brief_path),
            "items_processed": len(scored_items),
            "high_materiality_items": len([i for i in scored_items if i.get("materiality") == "A"]),
            "fetch_summary": self.fetch_log.get_summary(),
        }

        self.logger.info("=" * 60)
        self.logger.info(f"Pipeline complete. Summary:")
        self.logger.info(json.dumps(summary, indent=2))
        self.logger.info("=" * 60)

        return summary

    def _fetch_all(self) -> dict:
        """Fetch from all sources."""
        all_data = {}

        sources = [
            ("market_data", self.market_fetcher),
            ("news", self.news_fetcher),
            ("exchange", self.exchange_fetcher),
            ("earnings", self.earnings_fetcher),
        ]

        for source_name, fetcher in sources:
            try:
                self.logger.info(f"  Fetching {source_name}...")
                result = fetcher.fetch_all()
                all_data[source_name] = result

                # Cache raw results
                for item_name, item_data in result.items():
                    self.cache.save(
                        f"{source_name}/{item_name}",
                        item_data,
                        status=item_data.get("status", "unknown"),
                    )

            except Exception as e:
                self.logger.error(f"  Error fetching {source_name}: {str(e)}")
                self.fetch_log.log(source_name, "failure", error=str(e))

        return all_data

    def _process_data(self, raw_data: dict) -> list:
        """Process and normalize raw data."""
        items = []

        # Process news
        for source_name, source_result in raw_data.get("news", {}).items():
            if source_result.get("status") == "success":
                for article in source_result.get("data", {}).get("articles", []):
                    normalized = self.normalizer.normalize_news(article)
                    items.append(normalized)

        # Process market data
        for source_name, source_result in raw_data.get("market_data", {}).items():
            if source_result.get("status") in ["success", "partial"]:
                normalized = self.normalizer.normalize_market_data(
                    source_result.get("data", {}), source_name.lower()
                )
                items.append(normalized)

        # Process filings
        for source_name, source_result in raw_data.get("exchange", {}).items():
            if source_result.get("status") in ["success", "partial"]:
                for filing in source_result.get("data", []):
                    if isinstance(filing, dict):
                        normalized = self.normalizer.normalize_filing(filing)
                        items.append(normalized)

        # Process earnings
        for source_name, source_result in raw_data.get("earnings", {}).items():
            if source_result.get("status") in ["success", "partial"]:
                for earning in source_result.get("data", []):
                    if isinstance(earning, dict):
                        items.append(earning)

        # Deduplicate
        items = self.deduplicator.deduplicate(items)

        # Validate
        valid_items = []
        for item in items:
            valid_items.append(item)

        self.logger.info(f"  Processed {len(valid_items)} items from {len(raw_data)} sources")

        return valid_items


def main():
    """Run the pipeline."""
    try:
        pipeline = MarketIntelligencePipeline()
        summary = pipeline.run()
        return 0

    except Exception as e:
        print(f"FATAL ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
