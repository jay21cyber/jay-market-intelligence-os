.PHONY: help install test run clean cache-clean logs-clean format lint

help:
	@echo "Market Intelligence Pipeline — Makefile Commands"
	@echo ""
	@echo "Setup:"
	@echo "  make install       Install Python dependencies"
	@echo ""
	@echo "Running:"
	@echo "  make run           Run the full pipeline"
	@echo "  make run-verbose   Run with verbose output (debugging)"
	@echo ""
	@echo "Testing:"
	@echo "  make test          Run pytest tests"
	@echo "  make test-news     Test RSS news fetcher"
	@echo "  make test-market   Test market data fetcher"
	@echo "  make test-filings  Test BSE/NSE filings fetcher"
	@echo ""
	@echo "Maintenance:"
	@echo "  make clean         Remove cache and outputs"
	@echo "  make cache-clean   Clear cache only"
	@echo "  make logs-clean    Clear logs only"
	@echo "  make format        Format code with black"
	@echo "  make lint          Check code with flake8"
	@echo ""
	@echo "View Results:"
	@echo "  make view-brief    View today's brief"
	@echo "  make view-cache    List cached data"
	@echo "  make view-logs     View latest logs"
	@echo ""

install:
	pip install -r requirements.txt

run:
	python src/main.py

run-verbose:
	python -u src/main.py 2>&1 | tee debug.log

test:
	pytest tests/ -v

test-news:
	python -c "from src.fetchers.news_fetcher import RSSNewsFetcher; f = RSSNewsFetcher(); print(f.fetch())"

test-market:
	python -c "from src.fetchers.market_data_fetcher import MarketDataAggregator; m = MarketDataAggregator(); print(m.fetch_all())"

test-filings:
	python -c "from src.fetchers.bse_nse_fetcher import ExchangeFetcher; e = ExchangeFetcher(); print(e.fetch_all())"

test-materiality:
	python -c "from src.processors.materiality_scorer import MaterialityScorer; items = [{'type': 'news', 'title': 'RBI cuts rates', 'content': 'guidance change'}]; print(MaterialityScorer.score_batch(items))"

clean: cache-clean logs-clean
	rm -f outputs/daily_briefs/*.md
	@echo "Cleaned outputs/"

cache-clean:
	rm -f outputs/cache/*.json
	@echo "Cleared cache/"

logs-clean:
	rm -f outputs/logs/*.log
	@echo "Cleared logs/"

format:
	black src/ --line-length 100

lint:
	flake8 src/ --max-line-length 100

view-brief:
	@ls -1 outputs/daily_briefs/*.md | tail -1 | xargs cat | head -150

view-cache:
	@ls -lh outputs/cache/ | tail -10

view-logs:
	@tail -50 outputs/logs/*.log 2>/dev/null || echo "No logs yet"

# Docker support (optional)
docker-build:
	docker build -t jay-market-intel .

docker-run:
	docker run -v $(PWD)/outputs:/app/outputs jay-market-intel python src/main.py
