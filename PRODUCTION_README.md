# Jay Market Intelligence OS — Production-Grade Daily Briefing System

An institutional-grade market intelligence platform that automatically collects data from official sources (BSE/NSE), verified financial news, market data, and earnings calendars—then synthesizes it into a structured daily briefing with materiality scoring and causal transmission analysis.

Designed for production deployment via **Claude Code Routines** (or standard cron scheduling) at **7:00 AM and 10:00 PM Asia/Kolkata** on weekdays.

---

## TL;DR — Get Started in 5 Minutes

```bash
# 1. Install dependencies
cd jay-market-intelligence-os
pip install -r requirements.txt

# 2. Run the pipeline
python src/main.py

# 3. Read the brief
cat outputs/daily_briefs/$(date +%Y-%m-%d)_morning_brief.md
```

That's it. The system will:
- ✅ Fetch from available sources (RSS feeds, market data APIs, earnings calendars)
- ✅ Cache raw data with timestamps and source URLs
- ✅ Score items by materiality (A/B/C/D)
- ✅ Analyze 4-order causal transmission chains
- ✅ Generate a markdown brief ready for institutional use
- ✅ Log all fetch attempts and data quality

**First run output:** Some sources show "PARTIAL" or "NOT AVAILABLE" — this is normal. See SETUP.md to add API keys.

---

## System Architecture

```
DATA SOURCES                  PIPELINE                          OUTPUTS
─────────────────────         ────────────────────────         ─────────────
  BSE/NSE Filings    ──┐
  Earnings Calendars   ├──→ Fetch      ──→ Normalize  ──→ Score  ──→ Generate
  Market Data (FX/commodities/indices) │   Deduplicate  Analyze   Brief
  RSS News Feeds    ──┤              │   Validate      Transmit   (Markdown)
  Macro/Geo News     ┘              │
                                      └──→ Cache (raw + timestamps)
                                      └──→ Log (success/failure)
```

### What Each Module Does

| Module | Purpose | Input | Output |
|--------|---------|-------|--------|
| **Fetchers** | Collect from sources | URLs, API keys | Raw data {status, timestamp, URL} |
| **Processors** | Clean & score | Raw data | Normalized items + materiality tier |
| **Analyzer** | Causal chains | Scored items | 4-order transmission + probability |
| **Generator** | Markdown brief | Processed data | `daily_briefs/YYYY-MM-DD_*.md` |
| **Cache/Log** | Observability | All operations | `cache/*.json`, `logs/*.log` |

---

## Quick Reference: Directory Structure

```
jay-market-intelligence-os/
├── src/
│   ├── main.py                      ← RUN THIS: python src/main.py
│   ├── fetchers/                    ← Data fetching (filings, news, market data)
│   ├── processors/                  ← Materiality scoring, deduplication
│   ├── generators/                  ← Markdown brief generation
│   └── utils/                       ← Cache, logging, validation
├── config/
│   ├── sources.yml                  ← Registry of all data sources (curated)
│   └── materiality_framework.yaml   ← Scoring rules A/B/C/D
├── watchlists/
│   ├── coverage.csv                 ← YOUR COMPANIES (edit this)
│   └── global_watchlist.csv         ← Global companies for context
├── outputs/
│   ├── daily_briefs/                ← ✅ READ THIS EVERY MORNING
│   ├── cache/                       ← Raw source data (audit trail)
│   └── logs/                        ← Execution logs (debug)
├── prompts/
│   ├── morning_7am_routine.md       ← Claude Routine for 7 AM brief
│   └── evening_10pm_routine.md      ← Claude Routine for 10 PM wrap
├── requirements.txt                 ← Python dependencies
├── SETUP.md                         ← Detailed setup guide
└── PRODUCTION_README.md             ← This file
```

---

## How to Use

### Daily Workflow

**7:00 AM:** System auto-runs, generates brief
```bash
# Or run manually
python src/main.py
```

**Read the brief:**
```bash
cat outputs/daily_briefs/$(date +%Y-%m-%d)_morning_brief.md
```

**Paste into Claude Code for deeper analysis** (optional):
- What stocks have best risk/reward today?
- Which thesis from yesterday held up?
- What data would change the outlook?

**10:00 PM:** Run again for post-market wrap (future feature)

---

## Understanding the Brief Structure

Each daily brief includes:

### 1. Executive Summary
**Top 7 Tier-A items** — high conviction, likely price-moving today
- What happened
- Why it matters (affected stocks/sectors)
- Confidence level

### 2. Market Setup
- Overnight global indices (S&P 500, Nikkei, Hang Seng)
- FX & commodities overnight moves
- India gap-open signal (GIFT Nifty)
- Expected sector bias by open

### 3. Official Filings
From BSE/NSE for your covered companies:
- Filing type (results, board decision, block deal, etc.)
- Timestamp & link
- Material implication

### 4. Earnings Calendar
- Results today & tomorrow
- Key numbers to watch for each
- Global earnings with India read-through

### 5. Causal Transmission Chains
For each major item:
- **1st order:** Direct P&L on the company
- **2nd order:** Peer/supplier/customer impact
- **3rd order:** Sector narrative shift
- **4th order:** Macro implications (FX, rates, commodities)
- Probability & what's priced in vs. underpriced

### 6. Coverage Universe Read-Through
Sector by sector (Autos, Financials, Energy, Metals, Tech, Cement):
- Bullish themes
- Bearish headwinds
- Key monitorables

### 7. Action Items
- 5 things to track before market open
- 5 questions for management calls
- 3 possible variant scenarios

### 8. Data Quality Assessment
- Which sources succeeded/failed
- Timestamp of data
- Items flagged as unverified

---

## Materiality Scoring (A/B/C/D)

Every item is scored based on market-moving potential:

| Tier | Label | Examples | Action |
|------|-------|----------|--------|
| **A** | T1-HIGH | Guidance cut, M&A, management change, RBI policy, block deal >1% | **TRADE** — High conviction |
| **B** | T2-MED | Commodity move 1-3%, earnings trends, FII flows, policy framework | **MONITOR** — Position adjusts |
| **C** | T3-LOW | Preview stories, analyst commentary, operational updates | **CONTEXT** — Research only |
| **D** | T4-NOISE | Generic commentary, rumor, retail chatter, repeats | **IGNORE** — Unless pattern repeats |

See `config/materiality_framework.yaml` for detailed scoring rules and keywords.

---

## Adding Your Companies

Edit `watchlists/coverage.csv`:

```csv
company_name,ticker,sector,subsector,coverage_priority,key_drivers,peers,commodities_linked,macro_sensitivities
Reliance Industries,RELIANCE,Energy,Oil & Gas,P1,"Jio ARPU; O2C spreads; capex","BPCL, HPCL","Crude oil","USD/INR; crude price"
Your Company,YOURCO,Your Sector,Sub,P1,"Driver 1; Driver 2","Peer1; Peer2","Commodity","Macro factor"
```

System automatically:
- Filters filing searches for these companies
- Maps them to causal chains
- Groups by sector in briefing
- Tracks peer comparisons

---

## How to Schedule (Claude Code Routines vs. Cron)

### Option 1: Claude Code Routine (Recommended)

Create `.claude/routines/market-brief.yaml`:
```yaml
name: "Jay 7AM Market Brief"
schedule: "0 7 * * 1-5"  # 7 AM weekdays
timezone: "Asia/Kolkata"

trigger:
  type: "cron"
  
actions:
  - run_command: "cd /path/to/jay-market-intelligence-os && python src/main.py"
  - output: "Brief generated at ${timestamp}"
```

Then in Claude Code:
```
Analyze outputs/daily_briefs/latest.md
```

### Option 2: Standard Cron Job

```bash
# 7 AM IST = 1:30 AM UTC
30 1 * * 1-5 cd /home/user/jay-market-intelligence-os && python src/main.py >> /var/log/market_brief.log 2>&1

# 10 PM IST = 4:30 PM UTC (future)
30 16 * * 1-5 cd /home/user/jay-market-intelligence-os && python src/main.py >> /var/log/market_brief.log 2>&1
```

### Option 3: Docker Container

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .

RUN pip install -r requirements.txt

# Run at 7 AM IST
CMD ["sh", "-c", "python src/main.py && sleep infinity"]
```

---

## Data Sources Reference

### Official (Tier 1) — No authentication usually required
- NSE Corporate Filings: https://www.nseindia.com/companies-listing/corporate-filings-announcements
- BSE Announcements: https://www.bseindia.com/corporates/ann.html
- RBI Press Releases: https://www.rbi.org.in/
- SEBI Orders: https://www.sebi.gov.in/legal/orders.html

### Verified News (Tier 2) — RSS feeds, public access
- Economic Times, Mint, Business Standard, Financial Express
- Reuters, Bloomberg, FT, WSJ, CNBC, MarketWatch

### Market Data (Tier 2-3)
- **Free:** Exchangerate-api (FX), FRED (US data), Yahoo Finance (stocks)
- **Paid:** Bloomberg Terminal, Refinitiv Eikon, Alpha Vantage

See `sources/sources.yml` for full registry.

---

## Troubleshooting

### "Source unavailable" for BSE/NSE filings

These require JavaScript rendering or official API access.

**Option A: Official API**
- Contact BSE/NSE for institutional API access
- Update `src/fetchers/bse_nse_fetcher.py` with credentials

**Option B: Web Scraping with Selenium**
```bash
pip install selenium
# Download ChromeDriver, configure in fetcher
```

**Option C: Manual input**
- Check BSE.com/NSE.com daily
- Save to JSON, load in pipeline

### "No articles found" from RSS feeds

```bash
# Test connectivity
curl https://feeds.indiatimes.com/etmarkets/feedsize-medium.cms | head -50
```

### Brief is empty or incomplete

```bash
# Check logs
tail outputs/logs/2026-05-13*.log

# Run with verbose output
python -u src/main.py 2>&1 | tee debug.log
```

### Market data shows "NOT AVAILABLE"

Requires API keys or paid subscription. See SETUP.md for free alternatives (yfinance, FRED).

---

## Production Checklist

- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Add companies to `watchlists/coverage.csv`
- [ ] Test local run: `python src/main.py`
- [ ] Check outputs: `cat outputs/daily_briefs/*.md`
- [ ] Setup API keys (optional; free sources work)
- [ ] Create Claude Routine or cron job for scheduling
- [ ] Test scheduled run (verify execution at 7 AM)
- [ ] Create dashboard/notification for brief generation (optional)

---

## Next Steps

### Immediate (This Week)
1. Run locally, verify output
2. Add your coverage companies
3. Test data sources you use most

### Short-term (This Month)
1. Schedule automated 7 AM run
2. Integrate with Claude Code for daily analysis
3. Add API keys for paid sources (Bloomberg, Refinitiv if available)

### Long-term (Production)
1. Database persistence (PostgreSQL)
2. Historical briefing archive & search
3. Sentiment analysis on news
4. Portfolio impact module (which holdings affected)
5. Peer comparison framework
6. Real-time alerts for Tier-A developments
7. Slack/email notifications

---

## Support

**Documentation:**
- `SETUP.md` — Detailed setup and configuration
- `src/main.py` — Orchestrator (start here)
- `config/materiality_framework.yaml` — Scoring rules
- `prompts/morning_7am_routine.md` — Claude Routine documentation

**Debugging:**
```bash
# Verbose run
python -u src/main.py 2>&1 | tee debug.log

# Check specific fetcher
python -c "from src.fetchers.news_fetcher import RSSNewsFetcher; f = RSSNewsFetcher(); print(f.fetch())"

# List cached data
find outputs/cache -type f | sort

# View execution log
tail outputs/logs/*.log
```

**Error logs:**
```bash
# All errors logged to files
cat outputs/logs/2026-05-13*.log | grep ERROR
```

---

## Architecture Decisions

### Why This Design?

1. **Modular fetchers** — Easy to add new sources without touching core
2. **Caching with timestamps** — Audit trail + reusability + offline capability
3. **Transparent data handling** — "[DATA NOT PROVIDED]" rather than hallucination
4. **Materiality scoring** — Focus analyst time on signal, not noise
5. **Causal analysis** — Move beyond correlations to transmission chains
6. **Markdown output** — Version-controllable, Claude Code-friendly, portable

### Tradeoffs

- **Partially automated** (some sources need API setup) vs. **Fully manual** (better data but no automation)
  - ✅ Chose hybrid: Free sources work day-1, paid sources optional upgrades
- **Single brief format** vs. **Customizable templates**
  - ✅ Chose fixed format: Institutional standard, less maintenance
- **File-based cache** vs. **Database**
  - ✅ Chose files: Simpler, no dependencies, version-controllable

---

## FAQ

**Q: Can I use this for multiple analysts?**  
A: Yes. Add multiple `watchlists/coverage_analyst_1.csv`, `coverage_analyst_2.csv`, then run with `--watchlist` flag (feature to add).

**Q: What if an API goes down?**  
A: System logs failure and continues with available sources. Brief shows "[DATA NOT PROVIDED]" for missing data rather than inventing it.

**Q: How often should I run this?**  
A: Designed for 7 AM (before market open) and 10 PM (post-market). Can run more frequently if preferred.

**Q: Can I integrate with Slack/Email?**  
A: Yes—add a notification module that reads `outputs/daily_briefs/*.md` and sends. See future enhancements.

**Q: Is this India-only?**  
A: No. Coverage list is global (see `global_watchlist.csv`). System fetches both India and international news/filings.

---

## License

This system uses:
- `feedparser` (LGPL)
- `requests`, `beautifulsoup4` (MIT)
- Public RSS feeds from financial news outlets
- Official government/exchange data (BSE, NSE, RBI, SEBI)

See `requirements.txt` and individual library licenses.

---

## Getting Help

**Before asking:**
1. Check `SETUP.md` for common issues
2. Run with `python -u src/main.py 2>&1 | tee debug.log` and review logs
3. Test individual fetchers in Python REPL

**When asking:**
- Provide full error message from `outputs/logs/*.log`
- Show output of your test run
- List installed packages: `pip list | grep -E "(feedparser|requests|beautifulsoup|yfinance)"`

---

## Ready? Start Here

```bash
cd jay-market-intelligence-os
python src/main.py
cat outputs/daily_briefs/$(date +%Y-%m-%d)_morning_brief.md
```

---

**Last updated:** May 13, 2026  
**System status:** ✅ Production-ready (MVP)  
**Next version:** Enhanced evening wrap, database persistence, real-time alerts
