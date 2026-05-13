# Market Intelligence System — Setup & Operations

A production-grade daily market briefing system for institutional equity research. Fetches data from official sources (BSE/NSE), verified news, market data APIs, and earnings calendars. Generates a structured briefing with materiality scoring and causal transmission analysis.

## Quick Start (5 minutes)

### 1. Install dependencies

```bash
cd jay-market-intelligence-os
pip install -r requirements.txt
```

### 2. Run first test

```bash
python src/main.py
```

This will:
- Attempt to fetch from all available sources
- Cache raw outputs in `outputs/cache/`
- Generate a markdown brief in `outputs/daily_briefs/`
- Log execution to `outputs/logs/`

**Expected on first run:** Some sources will return "PARTIAL" because APIs require setup. This is normal.

### 3. Check output

```bash
# View today's brief
cat outputs/daily_briefs/$(date +%Y-%m-%d)_morning_brief.md

# View fetch log
tail -20 outputs/logs/$(date +%Y-%m-%d)*.log

# View raw cached data
ls outputs/cache/$(date +%Y-%m-%d)*.json
```

---

## Adding Your Companies to Coverage

Edit `watchlists/coverage.csv` to add/remove companies:

```csv
company_name,ticker,sector,subsector,coverage_priority,key_drivers,peers,commodities_linked,macro_sensitivities
Your Company,YOURCO,Sector Name,Sub,P1,"Driver 1; Driver 2","Peer1; Peer2","Commodity","Macro factor"
```

The system automatically:
- Filters BSE/NSE filing searches for companies in this list
- Maps them to causal chains
- Groups by sector for briefing organization

---

## API Setup & Configuration

### Free APIs (Recommended for MVP)

**FX Rates:**
- `exchangerate-api.com` — free tier: 1,500 calls/month
- No API key needed; baked into `src/fetchers/market_data_fetcher.py`

**News:**
- RSS feeds from ET, Mint, Business Standard, Reuters
- No API keys; feeds are public

**RBI/SEBI Releases:**
- Official RSS feeds; no API keys

### Paid APIs (For Production Upgrade)

**Market Data:**
```bash
# Install
pip install yfinance alpha-vantage

# Set API keys in ~/.env
ALPHA_VANTAGE_API_KEY=your_key_here
```

**BSE/NSE Filings:**
- BSE API: Contact BSE for institutional access
- NSE API: Contact NSE for institutional access
- Alternative: Use web scraping with Selenium (see `src/fetchers/bse_nse_fetcher.py`)

**Earnings Calendar:**
- Refinitiv/LSEG Eikon (professional)
- Bloomberg Terminal (professional)
- Seeking Alpha API (unofficial, use at own risk)

**Commodities:**
- Investing.com (web scrape with BeautifulSoup)
- Trading Economics API
- FRED API (US data; free)

---

## How to Connect to Claude Code Routines

### 1. Create a Claude Routine that runs the pipeline

```bash
# Edit or create a routine in your Claude Code setup
cat > .claude/routines/market_brief_7am.yaml << 'EOF'
name: "Jay 7AM Market Brief"
schedule: "0 7 * * 1-5"  # 7 AM weekdays, in UTC
timezone: "Asia/Kolkata"  # IST

trigger:
  type: "cron"
  expression: "0 1:30 * * 1-5"  # 1:30 AM UTC = 7 AM IST

actions:
  - run_command: "cd /path/to/jay-market-intelligence-os && python src/main.py"
  - send_to_claude: |
      Read the latest briefing from outputs/daily_briefs/*.md
      Analyze for key decision points and next steps
      Format as JSON for downstream workflow
EOF
```

### 2. Or run manually

```bash
# Run briefing generation
cd jay-market-intelligence-os
python src/main.py

# Then paste the output to Claude Code for analysis/annotation
cat outputs/daily_briefs/$(date +%Y-%m-%d)_morning_brief.md | pbcopy
```

### 3. Or integrate into a shell script

```bash
#!/bin/bash
# daily_brief.sh

cd /home/user/jay-market-intelligence-os/jay-market-intelligence-os

# Run pipeline
python src/main.py

# Check if brief was generated
BRIEF=$(ls -1 outputs/daily_briefs/*.md | sort | tail -1)

if [ -f "$BRIEF" ]; then
  echo "✅ Brief generated: $BRIEF"
  
  # Optional: Send to Slack, email, etc.
  # slack-send --file "$BRIEF" #markets-research
  
else
  echo "❌ Brief generation failed"
  exit 1
fi
```

Then schedule:
```bash
# Add to crontab (7 AM IST = 1:30 AM UTC)
30 1 * * 1-5 /home/user/jay-market-intelligence-os/daily_brief.sh >> /var/log/market_brief.log 2>&1
```

---

## Understanding the Data Flow

```
┌─────────────────┐
│  Fetch Phase    │  Multiple sources: BSE, NSE, news, market data, earnings
└────────┬────────┘
         │
         ├─→ SourceCache (cache/ dir with timestamps + source URL)
         │
         └─→ FetchLog (logs/ dir tracks success/failure)
             
┌─────────────────┐
│  Process Phase  │  Normalize, deduplicate, validate
└────────┬────────┘
         │
         └─→ DataNormalizer (common format)
             │
             └─→ DataDeduplicator (remove duplicates by hash)
                 │
                 └─→ DataValidator (check required fields)

┌─────────────────┐
│  Score Phase    │  Materiality A/B/C/D + Causal chains
└────────┬────────┘
         │
         ├─→ MaterialityScorer (keyword patterns + filing types)
         │
         └─→ CausalTransmissionAnalyzer (4-order chain analysis)

┌─────────────────┐
│  Generate Phase │  Markdown briefing
└────────┬────────┘
         │
         └─→ BriefGenerator (daily_briefs/ dir)
             └─→ Markdown with sections, tables, source links
```

---

## Materiality Scoring (A/B/C/D)

All items are scored based on market-moving potential:

- **A (T1-HIGH):** Direct P&L impact → Price moves today
  - Examples: Earnings guidance, M&A, management change, RBI policy, block deal >1% float
  - Action: TRADE

- **B (T2-MED):** Sector read-through or supply/demand shift
  - Examples: Commodity move 1-3%, earnings trends, FII flows, policy framework
  - Action: MONITOR

- **C (T3-LOW):** Context useful for research, not immediate
  - Examples: Preview stories, analyst commentary, operational updates
  - Action: CONTEXT

- **D (T4-NOISE):** Ignore unless pattern repeats
  - Examples: Generic market commentary, rumor, retail chatter
  - Action: IGNORE

See `config/materiality_framework.yaml` for detailed scoring rules.

---

## Causal Transmission Analysis

For each material item, the system maps:

1. **First-order:** Direct P&L on the named entity
   - Example: "RELIANCE guidance cut → lower earnings"

2. **Second-order:** Flow-through to peers, suppliers, customers
   - Example: "If RELIANCE cuts capex → LT, ABB lose orders"

3. **Third-order:** Sector-level narrative shift
   - Example: "Capex cycle weakening → infrastructure stocks underperform"

4. **Fourth-order:** Macro implications
   - Example: "Weaker capex → less commodity demand → crude down → CAD eases"

For each chain, the system also estimates:
- **Probability:** HIGH/MEDIUM/LOW of chain playing out
- **What's priced in:** Market consensus already reflected
- **What's underpriced:** Second-order effects not yet valued
- **Confirmation data:** What would prove/disprove the chain

---

## Adding New Data Sources

### 1. Create a new fetcher

```python
# In src/fetchers/my_source_fetcher.py

from .base_fetcher import BaseFetcher

class MySourceFetcher(BaseFetcher):
    def __init__(self):
        super().__init__(
            "My Data Source",
            "https://api.mysource.com/",
        )

    def fetch(self):
        """Fetch and return data."""
        try:
            # Your code here
            data = fetch_from_api()
            return self.mark_success(data)
        except Exception as e:
            return self.mark_failure(str(e))
```

### 2. Register in aggregator

```python
# In src/main.py or relevant aggregator

class MyAggregator:
    def __init__(self):
        self.fetchers = [
            MySourceFetcher(),
            # ... other fetchers
        ]
```

### 3. Update main pipeline

```python
# In src/main.py

# Step 1: Fetch
my_aggregator = MyAggregator()
raw_data["my_source"] = my_aggregator.fetch_all()
```

---

## Troubleshooting

### "Source unavailable" for BSE/NSE filings

**Issue:** BSE/NSE websites require JavaScript rendering or API access.

**Solution (Option 1 — Web Scraping with Selenium):**
```bash
pip install selenium

# Download ChromeDriver from https://chromedriver.chromium.org/
# Then update bse_nse_fetcher.py to use Selenium
```

**Solution (Option 2 — Official API):**
- Contact BSE/NSE for institutional API access
- Update fetchers with API credentials

**Solution (Option 3 — Manual input):**
- Check BSE.com and NSE.com manually
- Copy relevant filings to a JSON file
- Load file in the pipeline

### "No articles found" from RSS feeds

**Cause:** Network timeout or feed parsing error.

**Fix:**
```bash
# Test individual feeds
python -c "import feedparser; feed=feedparser.parse('https://feeds.indiatimes.com/...'); print(len(feed.entries))"

# Check internet connectivity
curl https://feeds.indiatimes.com/... | head -20
```

### Market data always returns "NOT AVAILABLE"

**Cause:** Requires API keys or paid subscription.

**Options:**
1. **Free:** Use yfinance (no key)
   ```bash
   pip install yfinance
   # Then update market_data_fetcher.py
   ```

2. **Paid:** Alpha Vantage, Refinitiv, Bloomberg
   ```bash
   export ALPHA_VANTAGE_API_KEY=your_key
   ```

### Brief is empty or incomplete

**Fix:**
1. Check log file: `tail outputs/logs/*.log`
2. Check cache: `ls -la outputs/cache/`
3. Run with verbose output: `python -u src/main.py 2>&1 | tee test.log`

---

## Directory Structure

```
jay-market-intelligence-os/
├── src/
│   ├── main.py                          # Orchestrator (run this)
│   ├── fetchers/
│   │   ├── base_fetcher.py              # Abstract base
│   │   ├── market_data_fetcher.py       # Indices, FX, commodities
│   │   ├── news_fetcher.py              # RSS/web news
│   │   ├── bse_nse_fetcher.py           # Exchange filings
│   │   └── earnings_fetcher.py          # Earnings calendars
│   ├── processors/
│   │   ├── data_processor.py            # Normalization, dedup
│   │   ├── materiality_scorer.py        # A/B/C/D scoring
│   │   └── causal_analyzer.py           # Transmission chains
│   ├── generators/
│   │   └── brief_generator.py           # Markdown generation
│   └── utils/
│       ├── cache.py                     # File-based cache
│       └── logger.py                    # Logging setup
├── config/
│   ├── sources.yml                      # Source registry (curated)
│   └── materiality_framework.yaml       # Scoring rules
├── watchlists/
│   └── coverage.csv                     # Your companies
├── outputs/
│   ├── daily_briefs/                    # Generated briefings (← READ THIS)
│   ├── cache/                           # Raw source data
│   └── logs/                            # Execution logs
├── requirements.txt                     # Python dependencies
└── SETUP.md                             # This file
```

---

## Data Sources Overview

### Official (Tier 1)
- NSE Corporate Filings: https://www.nseindia.com/companies-listing/corporate-filings-announcements
- BSE Announcements: https://www.bseindia.com/corporates/ann.html
- RBI Press Releases: https://www.rbi.org.in/
- SEBI Orders: https://www.sebi.gov.in/legal/orders.html

### Verified News (Tier 2)
- Economic Times, Mint, Business Standard, Financial Express, BQ Prime (Bloomberg Quint)
- Reuters, Bloomberg, Financial Times, WSJ
- CNBC, MarketWatch, Barron's

### Market Data
- Exchangerate-api.com (FX, free)
- Investing.com (commodities, web scrape)
- FRED (US data, free)
- Yahoo Finance / yfinance (stocks, free)

### Earnings Calendars
- NSE Results Calendar
- BSE Results Calendar
- Earnings Whispers (US)

---

## Next Steps

### Short-term (Week 1)
1. ✅ Set up and test locally
2. ✅ Add your coverage companies
3. Test fetchers; fix API setup where needed

### Medium-term (Month 1)
1. Schedule via Claude Code Routines or cron
2. Integrate with Slack/email notifications
3. Add database persistence (PostgreSQL) for historical data

### Long-term (Production)
1. Add official BSE/NSE API keys
2. Integrate Bloomberg/Refinitiv for institutional data
3. Add sentiment analysis on news
4. Build portfolio impact module (which holdings are affected)
5. Add peer comparison framework

---

## Support

**Logs and debugging:**
```bash
# Full trace
python -u src/main.py 2>&1 | tee debug.log

# Check specific fetcher
python -c "from src.fetchers.news_fetcher import RSSNewsFetcher; f = RSSNewsFetcher(); print(f.fetch())"

# List cached data
find outputs/cache -type f | sort
```

**Errors:**
- All errors logged to `outputs/logs/`
- Source status tracked in fetch logs
- Bad items recorded in cache with error details

---

## License & Attribution

This system uses:
- `feedparser` (LGPL) for RSS parsing
- `requests` & `beautifulsoup4` for web fetching
- Public RSS feeds from financial news outlets
- Data from official government/exchange sources (BSE, NSE, RBI, SEBI)

See `requirements.txt` for full dependency list.

---

**Ready to generate your first briefing?**
```bash
cd jay-market-intelligence-os
python src/main.py
```
