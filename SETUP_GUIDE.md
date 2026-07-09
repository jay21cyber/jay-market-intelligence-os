# Jay Market Intelligence OS — Automated Briefing Setup Guide

## Current Status

Your automated 7 AM IST market intelligence briefing system has been **initialized and tested**. The template structure is ready, but the system requires **live data source integration** to populate briefings automatically.

**Current time:** July 9, 2026 at 7:06 AM IST (routine running as scheduled)
**Briefing location:** `/jay-market-intelligence-os/briefings/2026-07-09_morning_0700_template.md`

---

## What's Ready

✅ Briefing template structure (12 sections, per your prompt format)
✅ Coverage universe defined (9 P1 + 6 P2 stocks)
✅ Source registry curated (25+ official/verified/social sources)
✅ Routing automation configured (7 AM IST on weekdays)
✅ Materiality & tier classification rules built in

---

## What's Needed: Live Data Integration

To move from **template to actionable briefing**, you need to connect live data sources:

### 1. **Global Markets Data** (Critical)
**What to fetch:**
- S&P 500, Nasdaq, Dow Jones, VIX closes (previous 24h)
- Nikkei 225, Hang Seng, Shanghai Composite (live Asian session)
- GIFT Nifty / SGX Nifty (India gap signal)
- Brent crude, gold, DXY, USD/INR, US 10Y yield

**Data sources & APIs:**
- **Bloomberg Terminal API** (if subscribed): `/bbg/quote/SPX`
- **Yahoo Finance API**: `https://query1.finance.yahoo.com/v10/finance/quoteSummary/^GSPC`
- **Trading View** (RSS): `https://s.tradingview.com/chart-data/`
- **CME FedWatch**: Spot rates via CME Group API
- **FRED (St. Louis Fed)**: `https://fred.stlouisfed.org/data/` (JSON API)

**Integration method:**
```python
# Python example (add to auto-brief script)
import yfinance as yf
spx = yf.Ticker("^GSPC").history(period="1d")
nifty = yf.Ticker("^NSEBANK").history(period="1d")
```

---

### 2. **NSE/BSE Corporate Filings** (Critical)
**What to fetch:**
- All BSE corporate announcements (last 24h)
- NSE corporate filings (last 24h)
- Board meeting outcomes, financial results, shareholding changes

**Data sources:**
- **BSE API**: `https://www.bseindia.com/api/announcements` (check rate limits)
- **NSE API**: `https://www.nseindia.com/api/corporate-filings` (web scraping may be needed)
- **Alternative:** Use financial data vendors (Quandl, Xignite, FactSet)

**Filter by ticker:**
```csv
RELIANCE, HDFCBANK, INFY, TCS, ICICIBANK, BHARTIARTL, MARUTI, TATAMOTORS, LT, 
SUNPHARMA, ADANIPORTS, ASIANPAINT, BAJFINANCE, COALINDIA, ONGC
```

---

### 3. **FII/DII Activity** (High Priority)
**What to fetch:**
- FII cash buying/selling (net ₹ Cr)
- DII activity
- 3-day trend
- FII Index Futures position

**Data sources:**
- **SEBI Official Data**: `https://www.sebi.gov.in/sebiweb/other/OtherAction.do?action=showfo` (daily publication, post-market)
- **NSE**: `https://www.nseindia.com/products/content/fii_dii/fii_dii.htm` (may require scraping)
- **Financial media:** Economic Times FII/DII tracker, Mint

**Note:** Usually published 5:30-6:30 PM IST same day or next morning

---

### 4. **Commodities Dashboard** (High Priority)
**What to fetch:**
- Brent crude price + 24h change
- Natural gas (Henry Hub)
- Gold (spot)
- Copper, Iron Ore, Coking Coal (LME/SHFE)
- Palm Oil (CBOT/MCX)

**Data sources:**
- **EIA (US Energy Info Admin)**: `https://www.eia.gov/opendata/` (crude, nat gas)
- **CME Group**: Commodity futures data
- **LME**: Metals prices `https://www.lme.com/en-US/pricing-and-data/pricing-data`
- **MCX India**: `https://www.mcxindia.com/` (crude, natural gas, metals)
- **Alternative API:** Alpha Vantage, Quandl commodity data

---

### 5. **Earnings Calendar** (Medium Priority)
**What to fetch:**
- Results announced today
- Results scheduled for today/tomorrow/next 3 trading days
- Company, ticker, time, street estimates

**Data sources:**
- **NSE Results Calendar**: `https://www.nseindia.com/companies-listing/corporate-filings-financial-results`
- **BSE Results Calendar**: `https://www.bseindia.com/corporates/ResultCalendar.aspx`
- **Web scraping:** Use BeautifulSoup (Python) to extract calendar tables

---

### 6. **Global Macro Events** (Medium Priority)
**What to fetch:**
- Fed speakers / FOMC decisions
- US economic releases (jobs, CPI, retail sales)
- ECB/BOJ policy signals
- Geopolitical news

**Data sources:**
- **Federal Reserve**: `https://www.federalreserve.gov/newsevents/pressreleases.htm` (official releases)
- **BLS (Bureau of Labor Statistics)**: `https://www.bls.gov/` (economic data)
- **Reuters/Bloomberg**: APIs (subscription) or RSS feeds
- **Twitter/X API**: Official central bank handles (@federalreserve, @RBI, @SEBI_India, @NSEIndia)

---

### 7. **Currency Pairs** (Medium Priority)
**What to fetch:**
- USD/INR spot
- DXY (Dollar Index)
- EUR/USD, GBP/USD, USD/CNY

**Data sources:**
- **OANDA Forex API**: Real-time FX data
- **Yahoo Finance**: Historical FX via yfinance
- **RBI**: Indicative rates `https://www.rbi.org.in/` (official spot)
- **FRED**: USD/INR historical data

---

## Implementation Roadmap

### Phase 1: Setup (Day 1)
- [ ] Choose primary data vendor (Bloomberg, Quandl, or free APIs)
- [ ] Install Python data library: `pip install yfinance pandas requests bs4`
- [ ] Test API authentication and rate limits
- [ ] Create data collection script template

### Phase 2: Critical Sources (Week 1)
- [ ] Integrate global markets (S&P 500, Nifty, crude, USD/INR)
- [ ] Integrate NSE/BSE filings feed
- [ ] Build briefing auto-population logic

### Phase 3: Medium-Priority Sources (Week 2)
- [ ] Add FII/DII tracking
- [ ] Add commodities dashboard
- [ ] Add earnings calendar

### Phase 4: Polish & Automation (Week 3)
- [ ] Add global macro events feed
- [ ] Set up scheduled task (cron/systemd timer at 6:45 AM IST)
- [ ] Add email/Slack delivery for finished brief
- [ ] Test end-to-end on a live market day

---

## Recommended Tech Stack

**Language:** Python 3.10+
**Libraries:**
```
requests              # HTTP for APIs
yfinance             # Yahoo Finance data
pandas               # Data manipulation
beautifulsoup4       # Web scraping (NSE/BSE)
python-dotenv        # Config & secrets
schedule             # Cron-like task scheduling
```

**Scheduling:**
- **Linux:** `systemd timer` (most reliable for production)
- **macOS:** `launchd`
- **Windows:** Task Scheduler or GitHub Actions

**Delivery:**
- Email (SMTP)
- Slack bot
- Artifact publish (Claude integration)

---

## Example: Minimal Auto-Brief Script

```python
#!/usr/bin/env python3
"""
Minimal briefing auto-generator
Run at 6:45 AM IST to populate 7 AM brief
"""

import yfinance as yf
import pandas as pd
from datetime import datetime

def fetch_global_markets():
    """Fetch overnight global market data"""
    symbols = {
        'S&P 500': '^GSPC',
        'Nasdaq': '^IXIC',
        'Brent Crude': 'BZ=F',
        'Gold': 'GC=F',
        'USD/INR': 'USDINR=X'
    }
    
    data = {}
    for name, ticker in symbols.items():
        try:
            df = yf.Ticker(ticker).history(period='1d')
            price = df['Close'].iloc[-1]
            change = df['Close'].pct_change().iloc[-1] * 100
            data[name] = {'price': price, 'change': change}
        except Exception as e:
            print(f"Error fetching {name}: {e}")
    
    return data

def fetch_nse_filings():
    """Stub: Fetch NSE filings (requires scraping or API access)"""
    # TODO: Implement BSE/NSE filings fetch
    pass

def populate_briefing(markets, filings):
    """Fill template with live data"""
    template = open('prompts/morning_7am.md').read()
    
    # Replace placeholders
    template = template.replace('[S&P 500]', str(markets['S&P 500']['price']))
    # ... more replacements
    
    return template

if __name__ == '__main__':
    markets = fetch_global_markets()
    filings = fetch_nse_filings()
    brief = populate_briefing(markets, filings)
    
    # Save
    timestamp = datetime.now().strftime('%Y-%m-%d_%H%M')
    with open(f'briefings/{timestamp}_morning.md', 'w') as f:
        f.write(brief)
    
    print("Brief populated and saved.")
```

---

## Data Quality Checklist

Before each brief is sent, verify:

- [ ] Global markets data is from last 24 hours
- [ ] NSE/BSE filings are current (same trading day or previous close)
- [ ] FII/DII data is latest available (usually post-market day before)
- [ ] Commodity prices are spot (not stale futures)
- [ ] USD/INR is RBI indicative spot or last traded price
- [ ] No [DATA NOT PROVIDED] markers remain except where data is genuinely unavailable

---

## Troubleshooting

**Problem:** "API rate limit exceeded"
- **Solution:** Add retry logic with exponential backoff; consider data vendor subscription

**Problem:** "NSE/BSE website structure changed; scraper broken"
- **Solution:** Switch to paid API provider (Quandl, FactSet) or RSS feeds

**Problem:** "FII/DII data not published yet"
- **Solution:** Use previous day's data; note in brief that data is provisional

**Problem:** "Brief runs but no notifications sent"
- **Solution:** Check email/Slack credentials; test delivery channel separately

---

## Next Steps

1. **Review this guide** and confirm data sources available to you
2. **Pick a primary data vendor** (Bloomberg terminal, free APIs, Quandl, etc.)
3. **Build the collection script** (Python recommended; can be minimal MVP)
4. **Test on one live market day** before scheduling automation
5. **Set up alerts** for when briefing fails (so you know if automation broke)

---

## Support

- **For source URLs:** See `sources/sources.yml` (fully curated tier 1, 2, 3)
- **For briefing format:** See `prompts/morning_7am.md` (exact template)
- **For coverage stocks:** See `watchlists/coverage.csv` (P1 & P2 with drivers)

**Questions?** The system is designed to be human-maintainable. Document any changes to source endpoints or data feeds in a `DATA_SOURCES_LOG.md` file.

---

*Brief system initialized July 9, 2026 at 7:06 AM IST. Ready for live data integration.*
