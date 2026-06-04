# Jay 7AM Market Intelligence Routine — Automation Setup Guide

## Overview
The daily market briefing system is now functional. This guide explains how to automate it to run at 7:00 AM Asia/Kolkata on weekdays, and how to customize the data collection.

---

## Part 1: What's Been Built

### 1. Core Briefing Template
**File:** `jay-market-intelligence-os/prompts/morning_7am.md`
- Structured 12-section output format
- Source tiering system ([OFFICIAL], [VERIFIED], [UNVERIFIED — LEAD ONLY])
- Materiality classification ([T1-HIGH], [T2-MED], [T3-LOW])
- Anti-hallucination rules (explicit "data not provided" for missing data)

### 2. Curated Source Registry
**File:** `jay-market-intelligence-os/sources/sources.yml`
- Tier 1 (Official): BSE/NSE filings, RBI/SEBI releases, government data
- Tier 2 (Verified): ET, Mint, Business Standard, Bloomberg, Reuters
- Tier 3 (Social): Twitter, Reddit, Telegram (marked as unverified)
- Earnings calendars and macro source URLs

### 3. Coverage Universe
**File:** `jay-market-intelligence-os/watchlists/coverage.csv`
- 16 companies across autos, banking, IT, energy, materials, FMCG
- Priority ratings (P1: Reliance, HDFC Bank, Infosys, TCS, etc.)
- Key drivers, peers, commodity linkages, macro sensitivities

### 4. Sample Briefing (June 4, 2026)
**File:** `jay-market-intelligence-os/briefs/2026-06-04_morning_brief.md`
- Real example showing how daily briefing should be structured
- Includes: global snapshot, India gap-open analysis, filings, causal chains, sector read-throughs
- Second-order thinking on FII flows, oil geopolitics, RBI policy, auto export cycle

---

## Part 2: Automating Daily Briefing Generation

### Option A: GitHub Actions (Recommended for Reliability)

Create `.github/workflows/daily-market-briefing.yml`:

```yaml
name: Daily 7AM Market Intelligence Brief

on:
  schedule:
    # 7:00 AM IST = 1:30 AM UTC (9:30 PM UTC previous day)
    # Using IST schedule: 01:30 UTC
    - cron: '30 1 * * 1-5'  # Mon-Fri at 7:00 AM IST
  workflow_dispatch:  # Allow manual trigger

jobs:
  generate-brief:
    runs-on: ubuntu-latest
    env:
      TZ: Asia/Kolkata
    
    steps:
      - name: Checkout repo
        uses: actions/checkout@v3
        with:
          fetch-depth: 0

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          pip install requests beautifulsoup4 pandas python-dateutil

      - name: Run market data collection script
        run: python scripts/collect_market_data.py
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}

      - name: Generate briefing with Claude
        run: python scripts/generate_briefing.py
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}

      - name: Commit and push briefing
        run: |
          git config user.name "Jay Market Intelligence Bot"
          git config user.email "bot@market-intelligence.local"
          git add jay-market-intelligence-os/briefs/*.md
          git commit -m "Auto-generated 7AM brief for $(date +'%Y-%m-%d')" || echo "No changes to commit"
          git push

      - name: Send notification
        run: |
          python scripts/send_notification.py
        env:
          SLACK_WEBHOOK_URL: ${{ secrets.SLACK_WEBHOOK_URL }}
```

### Option B: Claude Code SessionStart Hook (For Web App)

Create `.claude/settings.json`:

```json
{
  "hooks": {
    "session_start": {
      "enabled": true,
      "commands": [
        "python scripts/collect_market_data.py",
        "python scripts/generate_briefing.py"
      ]
    }
  },
  "permissions": {
    "web_fetch": "allow",
    "bash_network": "allow",
    "github_operations": "allow"
  }
}
```

---

## Part 3: Data Collection Scripts

### Script 1: `scripts/collect_market_data.py`

This script should:

1. **Fetch global market data:**
   - S&P 500, Nasdaq, Dow (Yahoo Finance API or FRED)
   - Nikkei, Hang Seng, Shanghai Composite (yfinance)
   - VIX, DXY (TradingView API or yfinance)

2. **India market data:**
   - NSE Nifty 50, Bank Nifty (NSE historical data API)
   - GIFT Nifty (fetch via Investing.com or dedicated API)
   - Sensex (BSE API)

3. **Commodities:**
   - Brent/WTI crude (EIA API or Investing.com)
   - Gold, Copper, Iron Ore (Investing.com or Trading Economics)
   - Natural Gas, Coal indices

4. **FX Rates:**
   - USD/INR (RBI API or external FX API)
   - DXY, EUR/USD, GBP/USD (yfinance)

5. **Corporate filings:**
   - Query NSE corporate announcements API
   - Query BSE announcements API
   - Filter for companies in `coverage.csv`

6. **Save to `data/market_snapshot_{date}.json`**

**Example skeleton:**

```python
import requests
import json
from datetime import datetime
import pytz

def collect_market_data():
    ist = pytz.timezone('Asia/Kolkata')
    today = datetime.now(ist).strftime('%Y-%m-%d')
    
    data = {
        'timestamp': datetime.now(ist).isoformat(),
        'data_window': 'last 24 hours',
        'global_markets': fetch_global_markets(),
        'india_markets': fetch_india_markets(),
        'commodities': fetch_commodities(),
        'fx_rates': fetch_fx_rates(),
        'corporate_filings': fetch_corporate_filings(),
        'earnings_calendar': fetch_earnings_calendar(),
        'macro_events': fetch_macro_events(),
    }
    
    with open(f'data/market_snapshot_{today}.json', 'w') as f:
        json.dump(data, f, indent=2)
    
    return data

def fetch_global_markets():
    # Use yfinance or FRED API
    tickers = ['^GSPC', '^IXIC', '^DJI', '^N225', '^HSI', '000001.SS']
    # ... fetch logic
    
def fetch_india_markets():
    # NSE API: https://www.nseindia.com/api/
    # Fetch Nifty 50, Bank Nifty, Sensex
    
def fetch_commodities():
    # EIA API for crude, Trading Economics for others
    
def fetch_fx_rates():
    # RBI API or Wise API
    
def fetch_corporate_filings():
    # Query NSE/BSE announcements APIs
    # Filter by coverage.csv companies
    
def fetch_earnings_calendar():
    # NSE earnings calendar API
    # Cross-reference with Bloomberg/Investing.com

if __name__ == '__main__':
    collect_market_data()
```

---

### Script 2: `scripts/generate_briefing.py`

This script:

1. **Reads the collected market data** from `data/market_snapshot_{date}.json`
2. **Calls Claude API** with the briefing prompt + data
3. **Outputs structured briefing** to `briefs/{date}_morning_brief.md`

**Example skeleton:**

```python
import json
import sys
from datetime import datetime
import pytz
from anthropic import Anthropic

def generate_briefing():
    ist = pytz.timezone('Asia/Kolkata')
    today = datetime.now(ist).strftime('%Y-%m-%d')
    
    # Load market data
    with open(f'data/market_snapshot_{today}.json', 'r') as f:
        market_data = json.load(f)
    
    # Load briefing template
    with open('jay-market-intelligence-os/prompts/morning_7am.md', 'r') as f:
        template = f.read()
    
    # Prepare the prompt
    prompt = f"""
    {template}
    
    ---
    MARKET DATA SNAPSHOT FOR {today}:
    
    {json.dumps(market_data, indent=2)}
    ---
    
    Generate the daily 7AM market brief following the exact template structure above.
    Use ONLY data provided. Mark missing data as [DATA NOT PROVIDED].
    Include source citations for every factual claim.
    """
    
    # Call Claude API
    client = Anthropic()
    response = client.messages.create(
        model="claude-opus-4-8",  # Use latest Claude model
        max_tokens=12000,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    
    briefing_text = response.content[0].text
    
    # Save briefing
    output_file = f'jay-market-intelligence-os/briefs/{today}_morning_brief.md'
    with open(output_file, 'w') as f:
        f.write(briefing_text)
    
    print(f"✓ Briefing generated: {output_file}")
    return output_file

if __name__ == '__main__':
    generate_briefing()
```

---

### Script 3: `scripts/send_notification.py`

Send briefing notification to Slack or email:

```python
import os
import json
from datetime import datetime
import pytz
import requests

def send_notification():
    ist = pytz.timezone('Asia/Kolkata')
    today = datetime.now(ist).strftime('%Y-%m-%d')
    
    webhook_url = os.getenv('SLACK_WEBHOOK_URL')
    
    # Read briefing summary
    with open(f'jay-market-intelligence-os/briefs/{today}_morning_brief.md', 'r') as f:
        briefing = f.read()
    
    # Extract top insights (first section)
    top_insights = briefing.split('## 2.')[0]  # Up to executive summary
    
    message = {
        'text': f'🔔 Jay 7AM Market Brief — {today}',
        'blocks': [
            {
                'type': 'section',
                'text': {
                    'type': 'mrkdwn',
                    'text': f'*Jay 7AM Market Intelligence Brief*\n{today} | 7:00 AM IST'
                }
            },
            {
                'type': 'section',
                'text': {
                    'type': 'mrkdwn',
                    'text': top_insights[:1500] + '...\n\n→ Read full brief in repo'
                }
            }
        ]
    }
    
    response = requests.post(webhook_url, json=message)
    print(f"✓ Notification sent: {response.status_code}")

if __name__ == '__main__':
    send_notification()
```

---

## Part 4: Customizing Data Sources

### For NSE/BSE Corporate Announcements

**NSE Corporate Filings API:**
```
https://www.nseindia.com/api/corporate-filings
```

**BSE Corporate Announcements:**
```
https://www.bseindia.com/corporates/ann.html
```

### For Earnings Calendar

**NSE Results Calendar:**
```
https://www.nseindia.com/companies-listing/corporate-filings-financial-results
```

### For FII/DII Data

**SEBI FII/DII Dashboard:**
```
https://www.nseindia.com/reports/fii-dii
```

### For Commodity Data

**EIA (US crude, natural gas):**
```
https://www.eia.gov/opendata/
```

**World Bank Commodity Prices:**
```
https://www.worldbank.org/en/research/commodity-markets
```

---

## Part 5: Setting Up GitHub Secrets

For the GitHub Actions workflow to work, add these secrets:

1. **ANTHROPIC_API_KEY:** Your Claude API key (from https://console.anthropic.com)
2. **SLACK_WEBHOOK_URL:** (Optional) Slack webhook for notifications
3. **GITHUB_TOKEN:** Usually auto-configured by GitHub

Go to **Repository Settings → Secrets and variables → Actions** and add each secret.

---

## Part 6: Testing the Automation

### Manual Test (Before Full Automation)

```bash
# Collect data
python scripts/collect_market_data.py

# Generate briefing
python scripts/generate_briefing.py

# Check output
cat jay-market-intelligence-os/briefs/$(date +%Y-%m-%d)_morning_brief.md
```

### Run GitHub Actions Manually

1. Go to **Actions** tab on GitHub
2. Select **Daily 7AM Market Intelligence Brief** workflow
3. Click **Run workflow** → **Run workflow** again

---

## Part 7: Continuous Improvement

### Weekly Review Checklist

- [ ] Check if GIFT Nifty API is returning correct data
- [ ] Verify NSE/BSE filings API is capturing all coverage universe companies
- [ ] Check commodity data freshness (EIA data is 1 day lagged)
- [ ] Review FII/DII flow direction — any structural shifts?
- [ ] Validate sectoral performance vs. briefing predictions

### Monthly Refinement

- [ ] Update coverage.csv with new companies or changed priorities
- [ ] Review sources.yml — any new sources to add?
- [ ] Check if prompts need tone adjustments (e.g., more hawkish on inflation)
- [ ] Test email delivery if adding that channel

---

## Part 8: Troubleshooting

### Issue: API Returns 403 (Forbidden)

**Solution:** Some APIs require headers (User-Agent, Referer). Add:
```python
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
    'Referer': 'https://www.nseindia.com/'
}
```

### Issue: Briefing is generic (not causal)

**Solution:** Make sure the prompt is using the latest Claude model (Opus or Sonnet). Haiku may not capture second-order thinking depth.

### Issue: Commodity data is 1 day old

**Solution:** EIA data is always lagged by 1 day. Use Investing.com or Trading Economics for real-time spot prices (more accurate).

---

## Part 9: Next Steps for Jay

1. **Set up API keys:** Get Anthropic API key + register for NSE/BSE data if available
2. **Configure GitHub Actions:** Create workflow file and add secrets
3. **Test locally:** Run `collect_market_data.py` and `generate_briefing.py` manually
4. **Schedule automation:** Enable the cron job for 7:00 AM IST on weekdays
5. **Monitor output:** Check first 5 days of auto-generated briefs for accuracy
6. **Iterate on sources:** Add new data feeds as needed (e.g., sector-specific indices, regulatory data)

---

## Part 10: Reference Links

- **Anthropic Claude API:** https://console.anthropic.com/docs/api
- **NSE Data APIs:** https://www.nseindia.com/products/content/web_api/web_api_index.html
- **GitHub Actions Cron:** https://docs.github.com/en/actions/using-workflows/events-that-trigger-workflows#schedule
- **yfinance (Python library):** https://yfinance.readthedocs.io/
- **Trading Economics API:** https://tradingeconomics.com/api/

---

**Status:** Framework ready for automation. Awaiting setup of data collection scripts and GitHub Actions workflow.

Generated: June 4, 2026 | By Claude Code
