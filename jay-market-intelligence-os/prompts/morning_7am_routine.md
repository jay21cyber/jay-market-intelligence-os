# Claude Routine: Jay 7AM Market Brief

**Trigger:** 7:00 AM Asia/Kolkata (1:30 AM UTC) on weekdays

**Purpose:** Generate institutional-grade market intelligence briefing for equity research analyst before NSE/BSE open.

---

## Routine Command

```bash
cd /path/to/jay-market-intelligence-os && python src/main.py
```

---

## What the Routine Does

1. **Fetches data from multiple sources:**
   - Official filings (BSE/NSE)
   - Earnings calendars
   - Market data (indices, FX, commodities)
   - Business/macro/geopolitical news

2. **Processes and scores:**
   - Normalizes data
   - Removes duplicates
   - Scores by materiality (A/B/C/D)
   - Analyzes causal transmission chains

3. **Generates markdown brief:**
   - Executive summary (top items)
   - Market setup (global overnight tape + gap analysis)
   - Official filings (by company)
   - Earnings calendar
   - Causal chains (first/second/third/fourth order)
   - Coverage read-through (sector-by-sector)
   - Action items (5 things to track, questions to ask, variant scenarios)

4. **Outputs:**
   - `outputs/daily_briefs/YYYY-MM-DD_morning_brief.md` ← **Read this**
   - `outputs/cache/` (raw source data with timestamps)
   - `outputs/logs/` (execution log)

---

## After the Routine Runs

### Step 1: Read the generated brief

```bash
cat outputs/daily_briefs/$(date +%Y-%m-%d)_morning_brief.md
```

### Step 2: Review quality

- Check data quality section at bottom
- Note which sources failed
- Verify top items match your expectations

### Step 3: Enhance with Claude Code analysis

Paste the brief into Claude Code and ask:
```
Based on this market briefing, provide:
1. Key decision points for today's trading
2. Which stocks/sectors have the highest conviction signal
3. What data releases or events could invalidate this thesis
4. Variant scenarios to monitor for
```

---

## Configuration

### Set timezone (if needed)

```bash
# In your Claude Code settings or cron:
export TZ=Asia/Kolkata
```

### Add companies to coverage

Edit `watchlists/coverage.csv` to include companies you research.

### Configure APIs

See `SETUP.md` for:
- Adding API keys for paid market data sources
- Setting up web scraping for BSE/NSE filings
- Configuring commodity/FX data feeds

---

## Expected Output Structure

```
# Jay 7AM Market Open Brief: 2026-05-13

## Executive Summary
Top 7 Tier-A items with:
- Company & ticker
- Materiality & source tier
- Affected sectors
- Action (TRADE/MONITOR/CONTEXT)

## Market Setup Today
- Overnight global markets (S&P, Nasdaq, Nikkei, Hang Seng)
- Gap-open signal (GIFT Nifty vs yesterday's close)
- Sector bias by opening (Financials, IT, Energy, etc.)

## Official Filings & Disclosures
- Each company with filing type, timestamp, link
- Materiality rating
- 1st/2nd/3rd order transmission implications
- Affected stocks beyond the company

## Earnings & Calendar
- Results today
- Results tomorrow
- Earnings calls with India read-through
- Key numbers to watch

## Causal Transmission Chains
- First-order impact
- Second-order (peer/supplier/customer)
- Third-order (sector)
- Fourth-order (macro)
- Probability & pricing status
- Confirmation data

## Coverage Universe Read-Through
By sector (Autos, Financials, Energy, Metals, Tech, Cement):
- Bullish developments
- Bearish developments
- Key monitorables

## What To Do Today
- 5 things to track before market open
- 5 questions for management calls
- 3 possible variant insights

## Data Quality Assessment
- Source success/failure rates
- Items flagged as unverified
```

---

## Troubleshooting

### Brief didn't generate

```bash
# Check logs
tail outputs/logs/*.log

# Run manually with verbose output
python -u src/main.py 2>&1 | tee test.log
```

### Filings/market data missing

This is normal on first setup. See `SETUP.md` for API configuration.

### Want to customize sections

Edit `src/generators/brief_generator.py` to change output format.

---

## Notes

- **Source transparency:** Every fact includes source tier (OFFICIAL, VERIFIED, UNVERIFIED)
- **No hallucination:** If data unavailable, brief says so explicitly
- **Causal rigor:** Transmission chains mapped with probability & assumptions
- **Materiality focus:** Only Tier-A items get immediate trading attention
- **Production-ready:** All outputs cacheable, loggable, traceable

---

**Next step:** Set up the 10 PM evening routine for post-market analysis.
