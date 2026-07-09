# Jay Market Intelligence OS — System Status

**Date:** July 9, 2026  
**Time:** 7:06 AM IST  
**Routine:** 7 AM India Market Open Intelligence Brief  
**Status:** ✅ **INITIALIZED & READY FOR DATA INTEGRATION**

---

## Routine Configuration

✅ **Schedule:** 7:00 AM IST on weekdays  
✅ **Market open:** 9:15 AM IST (2 hour 15 min buffer)  
✅ **Coverage universe:** 15 stocks (9 P1 + 6 P2)  
✅ **Briefing format:** 12-section institutional template  
✅ **Source registry:** 25+ curated sources (Tier 1/2/3)  
✅ **Materiality rules:** T1-HIGH / T2-MED / T3-LOW classification  
✅ **Source tier labels:** [OFFICIAL] / [VERIFIED] / [UNVERIFIED — LEAD ONLY]

---

## What Was Initialized Today

### 1. **Briefing Template Structure**
📄 **File:** `jay-market-intelligence-os/briefings/2026-07-09_morning_0700_template.md`

Template covers:
1. Overnight global markets (S&P 500, Nikkei, Hang Seng, crude, FX, rates)
2. India gap-open analysis (GIFT Nifty, sector bias)
3. India-specific overnight developments (BSE/NSE filings)
4. Key global macro events (Fed speakers, data releases, geopolitics)
5. FII/DII activity (provisional previous day)
6. Commodities dashboard (crude, metals, coal, agri)
7. Currency watch (USD/INR, DXY, cross-pairs)
8. Earnings & corporate events calendar
9. Economic data releases (India + global)
10. Top 5 watchlist items for today
11. Tail risks to monitor
12. Data confidence assessment

**Format rules:**
- All claims must be sourced: [OFFICIAL] / [VERIFIED] / [UNVERIFIED — LEAD ONLY]
- All items must be materiality-classified: T1-HIGH / T2-MED / T3-LOW
- Missing data: [DATA NOT PROVIDED] (never hallucinate)
- Contradictions: [CONFLICT: Source A vs B — unresolved]

---

### 2. **Live Data Source Integration Guide**
📄 **File:** `SETUP_GUIDE.md`

Comprehensive roadmap for connecting live data feeds:

**Critical sources (Phase 1, Week 1):**
- Global markets (S&P 500, Nasdaq, crude, gold, DXY, USD/INR, 10Y yields)
- NSE/BSE corporate filings
- GIFT Nifty pre-market signal

**High-priority sources (Phase 2, Week 2):**
- FII/DII activity (SEBI data)
- Commodities dashboard (CME, LME, EIA, MCX)
- Earnings calendar (NSE/BSE calendars)

**Medium-priority sources (Phase 3, Week 3):**
- Global macro events (Fed calendar, Bloomberg)
- Currency pairs (OANDA, Yahoo Finance)
- Policy news (RBI, SEBI, Ministry releases)

**Includes:**
- Specific API endpoints & URLs
- Python code example (yfinance, pandas integration)
- Implementation roadmap (3-week phased approach)
- Scheduling options (systemd, launchd, Windows Task Scheduler)
- Delivery channels (email, Slack, artifact publish)
- Data quality checklist

---

### 3. **Pre-Market Verification Checklist**
📄 **File:** `BRIEFING_CHECKLIST.md`

Printable, 8-minute manual verification checklist for Jay to use each morning:

**Sections:**
- Global markets (2 min): S&P 500, Nasdaq, Dow, VIX, overnight narrative
- India gap signal (3 min): GIFT Nifty level, estimated gap points, confidence
- FX & rates (1 min): USD/INR, DXY, US 10Y yield
- Commodities (2 min): Crude, nat gas, gold, copper, iron ore, coking coal
- India corporate announcements (5 min): 15-stock filing checklist
- Earnings calendar (2 min): Results today/tomorrow, street estimates
- FII/DII activity (1 min): Net flows, 3-day trend, interpretation
- RBI/policy news (1 min): Surprise central bank moves
- Global macro (2 min): Fed speakers, jobs, CPI, China data, geopolitics
- Sector bias summary (3 min): UP/DOWN/FLAT for 7 sectors + drivers
- Top 3 items for trading + 2 tail risks

**Purpose:** Keeps briefing grounded in real data, prevents hallucination, catches missing sources

---

### 4. **Repository Commits**
✅ **Branch:** `claude/serene-ptolemy-kcflgf`  
✅ **Commit:** `c498e9f` — "Initialize automated market intelligence briefing system"  
✅ **Files added:**
  - `BRIEFING_CHECKLIST.md` (fillable template)
  - `SETUP_GUIDE.md` (data integration roadmap)
  - `jay-market-intelligence-os/briefings/2026-07-09_morning_0700_template.md` (first brief)

---

## What Still Needs Implementation

### Data Source Connections (BLOCKING)

To move from **template → live briefings**, configure:

| Source | Priority | API/Method | Est. Setup Time |
|---|---|---|---|
| Global markets | Critical | yfinance / Bloomberg API | 30 min |
| NSE/BSE filings | Critical | Web scrape or vendor API | 2 hours |
| GIFT Nifty | Critical | NSE website or data vendor | 30 min |
| FII/DII data | High | SEBI scrape / vendor | 1 hour |
| Commodities | High | CME, EIA, LME, MCX | 1.5 hours |
| Earnings calendar | High | NSE/BSE calendar scrape | 1 hour |
| Global macro | Medium | Bloomberg, Reuters feeds | 1-2 hours |
| Currency pairs | Medium | OANDA or Yahoo Finance API | 30 min |

**Total estimated setup: 8-10 hours** (if starting from scratch)
**Can be phased:** Deploy global markets + gap signal by end of week, full system by end of month.

---

### Automation & Scheduling (FOLLOW-ON)

Once data sources are live:

1. **Script:** Create Python script to:
   - Fetch all data sources at 6:45 AM IST
   - Populate briefing template
   - Check for data anomalies ([DATA NOT PROVIDED], missing sources)
   - Save with timestamp to `briefings/` directory

2. **Scheduling:** Set up task to run script at 6:45 AM IST
   - Linux: `systemd timer`
   - macOS: `launchd`
   - Windows: Task Scheduler

3. **Delivery:** Email/Slack the briefing at 7:00 AM IST
   - Auto-format as markdown
   - Include links to all sources
   - Flag any data quality issues

4. **Alerting:** If script fails, notify Jay immediately
   - Missing sources
   - API rate limits
   - Data anomalies

---

## How to Use This System

### For Tomorrow's Brief (July 10, 2026)

**Option A: Manual (No automation yet)**
1. Print `BRIEFING_CHECKLIST.md`
2. Check each data point 6:45-8:00 AM IST
3. Fill in the checklist
4. Use checklist to populate template manually
5. Save to `briefings/2026-07-10_morning_0700.md`

**Option B: Semi-automated (Basic data fetch)**
1. Implement minimal Python script (yfinance + pandas)
2. Fetch global markets + USD/INR + crude
3. Manually add NSE/BSE announcements & earnings
4. Populate template
5. Save to `briefings/`

**Option C: Full automation (SETUP_GUIDE implementation)**
1. Follow 3-week roadmap in `SETUP_GUIDE.md`
2. Configure all data sources
3. Deploy scheduled task
4. System auto-generates brief at 6:45 AM, delivers by 7:00 AM

---

## Critical Anti-Hallucination Rules

Every briefing MUST follow:

✅ **Never invent data**
- If source unavailable: write `[DATA NOT PROVIDED]`
- If no filing announcements: write `[DATA NOT PROVIDED — no announcements today]`
- If FII/DII not published yet: write `[DATA NOT PROVIDED — provisional data from previous day]`

✅ **Always cite sources**
- Every factual claim needs [OFFICIAL] / [VERIFIED] / [UNVERIFIED — LEAD ONLY] label
- Every claim needs source URL + journalist name + date

✅ **Classify materiality**
- Every item tagged as T1-HIGH / T2-MED / T3-LOW
- Focus brief on T1 items; use T3 for context only

✅ **Flag contradictions**
- If Reuters says "market selloff" but ET says "rally": write `[CONFLICT: Reuters reports selloff; ET reports rally — unresolved]`

---

## Files in This System

```
/home/user/jay-market-intelligence-os/

├── README.md                                    # Project overview
├── SETUP_GUIDE.md                              # [NEW] Data integration roadmap
├── BRIEFING_CHECKLIST.md                       # [NEW] Daily verification checklist
├── SYSTEM_STATUS.md                            # [NEW] This file
│
├── jay-market-intelligence-os/
│   ├── watchlists/
│   │   ├── coverage.csv                        # 15 stocks, P1/P2, drivers
│   │   └── global_watchlist.csv
│   │
│   ├── prompts/
│   │   ├── morning_7am.md                      # Exact briefing template format
│   │   └── night_10pm.md                       # Evening brief (future)
│   │
│   ├── sources/
│   │   └── sources.yml                         # 25+ curated sources, Tier 1/2/3
│   │
│   └── briefings/
│       └── 2026-07-09_morning_0700_template.md # [NEW] First brief (template)
│
└── .git/
    └── branch: claude/serene-ptolemy-kcflgf  # [NEW] Feature branch pushed
```

---

## Next Actions for Jay

### **Immediately (Today)**
1. **Read:** `SETUP_GUIDE.md` — understand data integration requirements
2. **Review:** `BRIEFING_CHECKLIST.md` — get familiar with daily verification flow
3. **Decide:** Which data vendor to use (Bloomberg, Quandl, free APIs, custom vendor)

### **This Week**
1. **Procure:** Data access (APIs, subscriptions, or web scraping permissions)
2. **Build:** Minimal Python script for global markets + USD/INR + crude (Phase 1)
3. **Test:** Run script at 6:45 AM IST one live market day
4. **Deploy:** Schedule task to run daily at 6:45 AM IST

### **Next Week**
1. **Add:** NSE/BSE filings feed
2. **Add:** FII/DII data
3. **Add:** Earnings calendar
4. **Test:** Full brief generation, spot-check data quality

### **By End of Month**
1. **Complete:** All data sources connected (Phase 3)
2. **Add:** Delivery automation (email/Slack at 7:00 AM IST)
3. **Launch:** Daily automated briefing (no manual work except market events review)

---

## Support & Questions

- **Briefing template questions:** See `prompts/morning_7am.md` (exact format)
- **Coverage universe:** See `watchlists/coverage.csv` (stocks + drivers)
- **Source registry:** See `sources/sources.yml` (all 25+ sources with URLs)
- **Data integration:** See `SETUP_GUIDE.md` (APIs, Python examples, roadmap)
- **Daily checklist:** See `BRIEFING_CHECKLIST.md` (8-min verification flow)

---

## System Metrics

| Metric | Target | Current |
|---|---|---|
| Brief generation start | 6:45 AM IST | Not yet automated |
| Brief delivery time | 7:00 AM IST | Manual only |
| Data sources configured | 25 | 0 (template-ready) |
| Coverage stocks | 15 | Identified |
| Brief sections | 12 | Template ready |
| Data quality checks | Mandatory | Rule documented |

---

**System initialized:** July 9, 2026 at 7:06 AM IST  
**Status:** ✅ Ready for live data integration  
**Routine:** Scheduled to run daily at 7:00 AM IST  
**Next brief:** July 10, 2026 at 7:00 AM IST (manual mode)

---

*Automated market intelligence briefing system for senior equity research analyst covering Indian equities. Designed for pre-market institutional use (6:45-9:15 AM IST trading window).*
