"""Fetch business, macro, and geopolitical news from RSS/web sources."""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List

try:
    import feedparser
except ImportError:
    feedparser = None

from .base_fetcher import BaseFetcher


class RSSNewsFetcher(BaseFetcher):
    """Fetch news from RSS feeds of major financial outlets."""

    # Key Indian business news RSS feeds
    INDIA_NEWS_FEEDS = [
        ("Economic Times Markets", "https://feeds.indiatimes.com/etmarkets/feedsize-medium.cms"),
        ("Mint", "https://www.livemint.com/feed/rss/business.xml"),
        ("Business Standard", "https://www.business-standard.com/rss/latest.rss"),
        ("Financial Express", "https://www.financialexpress.com/feed/"),
    ]

    # Global macro and market news
    GLOBAL_NEWS_FEEDS = [
        ("Reuters Markets", "https://www.reutersagency.com/feed/?taxonomy=best-topics&output=rss"),
        ("CNBC Markets", "https://www.cnbc.com/id/100003114/device/rss/rss.html"),
    ]

    def __init__(self, region="india", max_articles=50):
        super().__init__(
            f"RSS News ({region})",
            "https://economictimes.indiatimes.com/ | https://www.livemint.com/",
        )
        self.region = region
        self.max_articles = max_articles

    def fetch(self) -> Optional[Dict[str, Any]]:
        """Fetch and parse RSS feeds."""
        if feedparser is None:
            return self.mark_failure(
                "feedparser library not installed. Install with: pip install feedparser"
            )

        feeds = self.INDIA_NEWS_FEEDS if self.region == "india" else self.GLOBAL_NEWS_FEEDS
        articles = []

        for feed_name, feed_url in feeds:
            try:
                feed = feedparser.parse(feed_url)

                if feed.get("bozo"):
                    # Feed parsing warning, but still try to extract articles
                    pass

                # Get articles from last 24 hours
                cutoff_time = datetime.now() - timedelta(hours=24)

                for entry in feed.get("entries", [])[:self.max_articles]:
                    try:
                        pub_date = datetime(*entry.published_parsed[:6]) if "published_parsed" in entry else None

                        if pub_date and pub_date > cutoff_time:
                            articles.append(
                                {
                                    "source": feed_name,
                                    "title": entry.get("title", ""),
                                    "link": entry.get("link", ""),
                                    "published": entry.get("published", ""),
                                    "summary": entry.get("summary", "")[:500],  # Truncate
                                }
                            )
                    except Exception as e:
                        # Skip malformed entries
                        continue

            except Exception as e:
                # Log but continue with other feeds
                continue

        if not articles:
            return self.mark_partial(
                articles,
                f"No articles found in {len(feeds)} RSS feeds in past 24h",
            )

        return self.mark_success({"articles": articles, "count": len(articles)})


class MacroDataNewsFetcher(BaseFetcher):
    """Fetch macro economic releases and central bank news."""

    def __init__(self):
        super().__init__(
            "Macro News",
            "https://www.rbi.org.in/ | https://www.federalreserve.gov/",
        )

    def fetch(self) -> Optional[Dict[str, Any]]:
        """Fetch macro-relevant news."""
        if feedparser is None:
            return self.mark_failure("feedparser library not installed")

        macro_feeds = [
            ("RBI Press Releases", "https://www.rbi.org.in/feeds/pressrelease.aspx"),
            ("SEBI Releases", "https://www.sebi.gov.in/feeds/news.rss"),
        ]

        articles = []
        for feed_name, feed_url in macro_feeds:
            try:
                feed = feedparser.parse(feed_url)
                cutoff_time = datetime.now() - timedelta(hours=24)

                for entry in feed.get("entries", [])[:20]:
                    try:
                        pub_date = (
                            datetime(*entry.published_parsed[:6])
                            if "published_parsed" in entry
                            else None
                        )

                        if pub_date and pub_date > cutoff_time:
                            articles.append(
                                {
                                    "source": feed_name,
                                    "title": entry.get("title", ""),
                                    "link": entry.get("link", ""),
                                    "published": entry.get("published", ""),
                                }
                            )
                    except:
                        continue

            except Exception as e:
                continue

        return self.mark_success({"macro_articles": articles, "count": len(articles)})


class GeopoliticalNewsFetcher(BaseFetcher):
    """Fetch geopolitical news that affects markets."""

    def __init__(self):
        super().__init__(
            "Geopolitical News",
            "https://www.bbc.com/news/ | https://www.reuters.com/world/",
        )

    def fetch(self) -> Optional[Dict[str, Any]]:
        """Fetch geo-relevant news."""
        if feedparser is None:
            return self.mark_failure("feedparser library not installed")

        geo_feeds = [
            ("BBC World", "http://feeds.bbc.co.uk/news/rss.xml"),
            # Add more as needed
        ]

        articles = []
        for feed_name, feed_url in geo_feeds:
            try:
                feed = feedparser.parse(feed_url)
                cutoff_time = datetime.now() - timedelta(hours=24)

                for entry in feed.get("entries", [])[:15]:
                    try:
                        if any(
                            keyword in entry.get("title", "").lower()
                            for keyword in [
                                "india",
                                "china",
                                "usa",
                                "fed",
                                "ecb",
                                "war",
                                "sanctions",
                                "trade",
                            ]
                        ):
                            pub_date = (
                                datetime(*entry.published_parsed[:6])
                                if "published_parsed" in entry
                                else None
                            )

                            if pub_date and pub_date > cutoff_time:
                                articles.append(
                                    {
                                        "source": feed_name,
                                        "title": entry.get("title", ""),
                                        "link": entry.get("link", ""),
                                        "published": entry.get("published", ""),
                                    }
                                )
                    except:
                        continue

            except Exception as e:
                continue

        return self.mark_success({"geo_articles": articles, "count": len(articles)})


class NewsAggregator:
    """Aggregate all news fetchers."""

    def __init__(self):
        self.fetchers = [
            RSSNewsFetcher(region="india"),
            RSSNewsFetcher(region="global"),
            MacroDataNewsFetcher(),
            GeopoliticalNewsFetcher(),
        ]

    def fetch_all(self) -> Dict[str, Any]:
        """Fetch all news sources."""
        results = {}
        for fetcher in self.fetchers:
            try:
                result = fetcher.fetch()
                results[fetcher.name] = result
            except Exception as e:
                results[fetcher.name] = fetcher.mark_failure(str(e))

        return results
