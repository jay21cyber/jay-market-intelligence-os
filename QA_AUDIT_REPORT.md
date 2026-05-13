# Production QA Audit Report
**Date:** 2026-05-13  
**System:** Jay Market Intelligence Daily Briefing  
**Audit Scope:** End-to-end testing, code inspection, data quality, source availability

---

## OVERALL STATUS: **FAIL** (MVP-grade, not production-ready)

**Confidence for daily production use: 25%**

The system runs without crashing and has good architecture, but critical functionality is either broken, stubbed out, or non-functional. Multiple core features don't work as advertised. See priority fixes section.

---

## 1. EXECUTION TEST: ✅ PASS (with caveats)

**Test:** `python src/main.py`  
**Result:** ✅ Runs to completion without crashes  
**Details:**
- Completes all 6 pipeline steps in <1 second
- Creates output files (brief, cache, logs)
- Structured logging works
- Error handling doesn't crash system

**However:**
- No actual data in output despite fetchers running
- Brief is 90% placeholder text
- Fetch log not populated (empty dict)

---

## 2. LIVE DATA FETCHING: ⚠️ MOSTLY FAIL

### What's Actually Fetching Live Data:
✅ **FX Rates (exchangerate-api.com)** — SUCCESS
- USD/INR: 95.67 (cached with timestamp)
- EUR/USD, GBP/USD, USD/CNY: All working
- **Status:** Real API call succeeding

❌ **Everything else:**
- **RSS News:** Needs feedparser (not installed) — FAILURE
- **BSE/NSE Filings:** Hardcoded mock data, never actually scrapes — STUB
- **Earnings Calendar:** Mock data "[REQUIRES BSE API]" — STUB  
- **Market Indices:** Mock data "NOT_AVAILABLE_IN_DEMO" — STUB
- **Commodities:** Mock data "NOT_AVAILABLE_IN_DEMO" — STUB
- **Interest Rates:** Mock data "NOT_AVAILABLE_IN_DEMO" — STUB

**Critical Issue:** Only 1 out of 8 fetchers is actually working. The other 7 return placeholder strings instead of attempting real fetches.

---

## 3. WATCHLIST FILTERING: ⚠️ PARTIAL

**Test:** Check if company-specific filings filter using coverage.csv

**Code inspection:**
- ✅ Watchlist IS loaded: 15 companies (RELIANCE, HDFCBANK, INFY, etc.)
- ✅ Path to watchlist correct
- ✅ CSV parsing working

**Problem:**
- ❌ BSE/NSE fetchers load watchlist but NEVER USE IT
- They return hardcoded mock data like `"ticker": "[CHECK WATCHLIST]"`
- Watchlist integration is there but commented/stubbed

**Example:**
```python
# Line 60-70 in bse_nse_fetcher.py
filings = [
    {
        "company": "[FETCHING REQUIRES API OR JS RENDERING]",  # ← Placeholder
        "ticker": "[CHECK WATCHLIST]",  # ← Loaded but ignored
        # ...
    }
]
```

---

## 4. SOURCE URLS IN CACHE: ✅ PASS

**Test:** Are source URLs preserved in raw cache?

**Result:** ✅ YES, all cache entries have:
- `source_url`: The API/website URL
- `fetched_at`: ISO timestamp
- `status`: success/failure/partial
- Full source metadata preserved

**Example from FX fetch:**
```json
{
  "source_name": "FX Rates",
  "source_url": "https://www.xe.com/ | https://api.exchangerate-api.com/",
  "fetched_at": "2026-05-13T06:50:26.062095",
  "status": "success",
  "data": {
    "USD/INR": 95.67,
    "EUR/USD": 1.1737...
  }
}
```

✅ Audit trail is good.

---

## 5. SOURCE CITATIONS IN BRIEF: ❌ FAIL

**Test:** Does markdown brief cite source links for every claim?

**Result:** ❌ NO. The brief is 100% templated with zero source links.

**Examples of missing citations:**
```markdown
## Market Setup Today

| Asset | Level | Implication |
|---|---|---|
| S&P 500 | [NOT PROVIDED] | Global risk sentiment |
| USD/INR | [NOT PROVIDED] | IT export revenue, import costs |
```

Even though FX data WAS fetched (95.67 USD/INR), the brief shows "[NOT PROVIDED]"

```markdown
## Official Filings & Disclosures

[DATA NOT PROVIDED] Check BSE/NSE announcements directly
```

No attempt to show actual data.

**Critical Problem:** Brief doesn't consume any actual data from the pipeline. It's a static template with placeholders.

---

## 6. FAILED SOURCES MARKED: ⚠️ PARTIAL

**Test:** Are failed sources clearly marked?

**Result:** ⚠️ PARTIALLY. Failures ARE logged in cache, but brief doesn't report them.

**What happens:**
- ✅ Cache files DO mark failures: `"status": "failure"` with error messages
- ❌ Brief doesn't read or display these failures
- Brief just says "[DATA NOT PROVIDED]" for everything

**Example from cache (NSE filings):**
```json
{
  "status": "failure",
  "error": "feedparser library not installed. Install with: pip install feedparser"
}
```

This error message is in the cache but never makes it to the brief.

---

## 7. MARKET DATA CURRENCY: ⚠️ UNKNOWN

**Test:** Are market data points current or stale?

**Issue:** Most market data fetchers don't actually fetch anything, so can't assess.

**For the ONE working fetcher (FX):**
- Timestamp: 2026-05-13T06:50:26 (just generated)
- USD/INR: 95.67
- **Assumption:** exchangerate-api returns current rates ✅

**But:**
- Can't verify if rates are EOD or intraday
- No volatility/bid-ask spread data
- No timestamp on the actual exchange data

---

## 8. EARNINGS CALENDAR USEFULNESS: ❌ FAIL

**Status:** Completely broken

**What's in cache:**
```json
{
  "company": "[REQUIRES BSE API]",
  "ticker": "[CHECK WATCHLIST]",
  "results_date": "[API DEPENDENT]",
  "type": "Quarterly Results",
  "note": "BSE API integration required"
}
```

**What's in brief:**
```markdown
[DATA NOT PROVIDED] Check NSE/BSE results calendar
```

**Reality:**
- Zero earnings data
- No dates
- No company info
- Analyst must check calendars manually

---

## 9. MATERIALITY SCORER: ✅ PASS (but not being used)

**Test:** Does scorer correctly identify price-moving filings?

**Code test:**
```
RBI cuts repo rate by 25 bps → Tier A ✅ (TRADE)
Reliance Q1 earnings beat   → Tier A ✅ (TRADE)
Market sentiment improves   → Tier D ✅ (IGNORE)
```

**Scoring logic works correctly.**

**Problem:** Scorer never gets real data to score because fetchers return mock data.

---

## 10. CAUSAL CHAIN ANALYSIS: ⚠️ PARTIAL (Generic)

**Test:** Is causal analysis news-specific or generic template?

**Result:** Mostly generic template.

**What's in brief:**
```markdown
### Sample Transmission Chain

**Source:** 

1. **First-Order:** Direct P&L impact on named entity
2. **Second-Order:** Peers of  face similar headwinds/tailwinds
3. **Third-Order:** Sector structural change
4. **Fourth-Order:** FX/rates/commodity complex implications

**Affected Sectors:** Cross-sector
**Probability:** MEDIUM (50-80%)
```

**Problems:**
- Empty "Source:" field (no actual item)
- Generic template language not filled in
- "Peers of  face..." — blank company name
- "Sector" = "Cross-sector" (too generic)
- No actual company-specific analysis

**Code inspection:** CausalTransmissionAnalyzer exists and has logic, but:
- Returns generic templates for everything
- Doesn't use company/ticker data
- Probability estimation is hardcoded

---

## 11. HARDCODED EXAMPLES & PLACEHOLDERS

**Found 47+ hardcoded placeholders:**

### In Fetchers:
1. **market_data_fetcher.py**
   - `"status": "NOT_AVAILABLE_IN_DEMO"` (Commodities, Indices, Interest Rates)
   - `"note": "Requires yfinance or paid market data API"`
   - Lines 22, 28, 56, 61, 96

2. **bse_nse_fetcher.py**
   - `"company": "[FETCHING REQUIRES API OR JS RENDERING]"`
   - `"ticker": "[CHECK WATCHLIST]"`
   - `"results_date": "[API DEPENDENT]"`
   - Lines 63-68, 103-107

3. **earnings_fetcher.py**
   - `"results_date": "[API DEPENDENT]"`
   - Lines 33, 49

4. **news_fetcher.py**
   - Only one that attempts real fetches (but fails due to missing feedparser)

### In Generator:
5. **brief_generator.py**
   - 12 hardcoded `"[NOT PROVIDED]"` strings
   - 15 hardcoded placeholder tables/sections
   - Lines 110-129 (Market Setup) never uses actual data

### In Analysis:
6. **causal_analyzer.py**
   - Generic placeholder chains for all items
   - Returns same structure regardless of input

---

## 12. TOP 10 WEAKNESSES (Severity Order)

### 🔴 CRITICAL:

1. **Generator doesn't use data** (Brief is template, not dynamic)
   - FX data fetched but not displayed
   - Filings loaded but not shown
   - No real market levels in brief
   - **Impact:** Brief useless for daily trading; always says "[NOT PROVIDED]"

2. **7 out of 8 fetchers are stubs** (Mock data, not real)
   - BSE/NSE return hardcoded `[REQUIRES API]`
   - Earnings return hardcoded `[API DEPENDENT]`
   - Commodities/indices return `[NOT_AVAILABLE_IN_DEMO]`
   - **Impact:** System only works for FX; everything else is placeholder

3. **Feedparser missing but not installed** (Dependency error)
   - RSS news requires feedparser
   - Not in requirements.txt until user installs manually
   - All news fetchers fail silently
   - **Impact:** No news data at all

4. **Causal chains are generic templates** (Not company-specific)
   - Returns same structure for all items
   - No actual linkage to news/events
   - Probability always "MEDIUM (50-80%)"
   - **Impact:** Analysis section is boilerplate noise

5. **Watchlist loaded but ignored** (Integration incomplete)
   - Fetchers have watchlist but return mock data anyway
   - No filtering by covered companies
   - No peer comparison
   - **Impact:** System doesn't know which companies to focus on

### 🟡 MAJOR:

6. **No earnings data in calendar** (Non-functional)
   - BSE/NSE calendar returns `[REQUIRES BSE API]`
   - System can't tell analyst what earnings are due
   - **Impact:** Missing key catalyst for trading

7. **Market data never appears in brief** (Disconnect in pipeline)
   - FX data IS fetched successfully
   - Brief never displays it
   - Shows "[NOT PROVIDED]" for USD/INR despite having 95.67
   - **Impact:** Analyst sees "NO DATA" but system has it

8. **Errors logged but not reported** (Silent failures)
   - Cache shows "feedparser not installed"
   - Brief never mentions this
   - Analyst doesn't know RSS feeds failed
   - **Impact:** Analyst thinks news is just empty, not broken

9. **No materiality filtering in brief** (Tier-A items get lost)
   - Scorer rates items A/B/C/D
   - Brief doesn't use these ratings
   - Treated as 6 items (all equally useless generic data)
   - **Impact:** Can't distinguish signal from noise

10. **Timestamps not synchronized** (Audit trail breaks)
    - Cache timestamp: 06:50:26
    - Brief timestamp: 06:50
    - Unclear which version of data is in brief
    - **Impact:** Can't audit which data version was used

---

## 13. TOP 10 PRIORITY FIXES (Implementation Order)

### Phase 1: Fix Core Pipeline (Day 1 - Make it functional)

**1. [CRITICAL] Fix brief generator to use actual data**
   - File: `src/generators/brief_generator.py`
   - Problem: All "if market_data:" checks are useless; returns hardcoded "[NOT PROVIDED]"
   - Fix: Populate market data section with actual FX rates, commodities, indices
   - Time: 45 min
   - Test: Brief shows "USD/INR: 95.67" not "[NOT PROVIDED]"

**2. [CRITICAL] Add feedparser to requirements.txt + install it**
   - File: `requirements.txt`
   - Problem: RSS news fetchers need feedparser but it's not in dependencies
   - Fix: Add `feedparser>=6.0.0`, run `pip install -r requirements.txt`
   - Time: 5 min
   - Test: RSS fetchers return articles, not "feedparser not installed"

**3. [CRITICAL] Implement basic BSE/NSE scraper or document API access**
   - File: `src/fetchers/bse_nse_fetcher.py`
   - Problem: Returns hardcoded mock data, never attempts real fetch
   - Fix Option A: Add requests + BeautifulSoup scraping (30 min, risky/may break on website changes)
   - Fix Option B: Document how to get BSE/NSE API keys + add placeholder for auth (10 min, honest)
   - Time: 10-30 min depending on choice
   - Test: At least attempt to fetch, fail gracefully with "API not configured"

**4. [CRITICAL] Add actual data to brief for earnings calendar**
   - File: `src/generators/brief_generator.py`
   - Problem: Earnings section always says "[DATA NOT PROVIDED]"
   - Fix: Extract earnings from processed_items, display in table
   - Time: 30 min
   - Test: Brief shows "Company | Date | Watch" table with real data

**5. [MAJOR] Make causal chains company-specific, not generic**
   - File: `src/processors/causal_analyzer.py`
   - Problem: Returns same template for all items
   - Fix: Use item.company + title to generate specific chains (e.g., "RELIANCE crude exposure" vs. generic "peer impact")
   - Time: 45 min
   - Test: Chain changes based on which company/sector

### Phase 2: Data Quality (Day 2 - Make it accurate)

**6. [MAJOR] Filter filings by watchlist + show only covered companies**
   - File: `src/fetchers/bse_nse_fetcher.py`
   - Problem: Loads watchlist but ignores it, returns all mock data
   - Fix: When fetching, only include companies in `self.covered_companies`
   - Time: 15 min
   - Test: Brief only shows RELIANCE, TCS, etc. (not random companies)

**7. [MAJOR] Populate earnings calendar with real dates (hardcoded for MVP)**
   - File: `src/fetchers/earnings_fetcher.py`
   - Problem: "[REQUIRES BSE API]" forever
   - Fix: Create `static_earnings.csv` with upcoming earnings dates, load for now
   - Time: 15 min
   - Test: Brief shows "TCS Q1 results on 17-May" + 5 other dates

**8. [MAJOR] Add materiality-based filtering to brief output**
   - File: `src/generators/brief_generator.py`
   - Problem: Brief doesn't use A/B/C/D scores
   - Fix: Only show Tier-A and Tier-B items; mark Tier-C as context
   - Time: 15 min
   - Test: Brief prioritizes "RBI rate cut" over "market commentary"

**9. [MEDIUM] Sync timestamps across pipeline**
   - File: `src/main.py` + `src/generators/brief_generator.py`
   - Problem: Cache timestamp ≠ brief timestamp
   - Fix: Use same timestamp for entire run
   - Time: 10 min
   - Test: All timestamps show 06:50:26 (not 06:50)

**10. [MEDIUM] Create data quality summary showing which sources worked**
   - File: `src/generators/brief_generator.py`
   - Problem: "News Sources | SUCCESS" even though RSS fetchers failed
   - Fix: Read actual fetch status from cache, show "✅ FX" / "❌ RSS (feedparser missing)" / "⚠️ BSE (API required)"
   - Time: 20 min
   - Test: Brief shows which sources succeeded/failed with reasons

---

## 14. EXACT FILES NEEDING MODIFICATION

```
CRITICAL (Must fix for MVP):
  src/generators/brief_generator.py         (Lines 104-130, 155-173, 197-209)
  src/fetchers/bse_nse_fetcher.py           (Lines 47-78, 81-120)
  src/fetchers/earnings_fetcher.py          (Lines 19-72)
  requirements.txt                          (Add feedparser)

MAJOR (Fix within one week):
  src/processors/causal_analyzer.py         (Lines 91-185)
  src/generators/brief_generator.py         (Data quality section)
  src/fetchers/news_fetcher.py              (Ensure feedparser installed)

MEDIUM (Nice to have):
  src/main.py                               (Timestamp sync)
  src/processors/materiality_scorer.py      (Verify it's used)
```

---

## 15. COMMANDS TO RUN LOCALLY

```bash
# 1. Install missing dependencies
pip install feedparser beautifulsoup4

# 2. Test FX fetcher (only working one)
python -c "from src.fetchers.market_data_fetcher import FXRatesFetcher; f = FXRatesFetcher(); print(f.fetch())"

# 3. Test watchlist loading
python -c "from src.fetchers.bse_nse_fetcher import BSEFilingsFetcher; f = BSEFilingsFetcher(); print(f.covered_companies)"

# 4. Test materiality scorer
python -c "from src.processors.materiality_scorer import MaterialityScorer; items = [{'type': 'news', 'title': 'RBI rate cut', 'content': 'surprise'}]; print(MaterialityScorer.score_batch(items))"

# 5. Full run with verbose logging
python -u src/main.py 2>&1 | tee full_run.log

# 6. Check what's in cache
ls -lh outputs/cache/

# 7. Inspect FX data in cache
python -c "import json; f = open('outputs/cache/2026-05-13_market_data_fx_rates.json'); print(json.dumps(json.load(f), indent=2))"

# 8. Count placeholders in brief
grep -c "\[NOT PROVIDED\]\|\[DATA NOT PROVIDED\]\|\[REQUIRES\]\|\[API DEPENDENT\]" outputs/daily_briefs/*.md
```

---

## 16. REVISED IMPLEMENTATION PLAN FOR v0.2

### Phase 1: Core Fixes (This Week)
- [ ] Install feedparser; commit to requirements.txt
- [ ] Fix brief generator to consume actual market_data dict
- [ ] Display FX rates in brief (USD/INR with source + timestamp)
- [ ] Implement basic web scraper for BSE/NSE (or document API auth)
- [ ] Extract actual earnings from processed data
- [ ] Show fetch success/failure in brief for each source
- [ ] Test end-to-end with actual data

**Target: Brief shows real FX data + news headlines (if feedparser works) + acknowledgment of missing filings/earnings**

### Phase 2: Data Enrichment (Week 2)
- [ ] Add hardcoded earnings calendar (CSV) for next 5 trading days
- [ ] Make causal chains company-specific (use ticker in analysis)
- [ ] Filter filings by watchlist
- [ ] Add materiality-based sorting to brief
- [ ] Improve error messages (show why data is missing)

**Target: Brief is 40% real data (FX, news, causal chains) + 60% honest placeholders**

### Phase 3: Production Readiness (Week 3)
- [ ] Switch from file-based cache to database (optional but recommended)
- [ ] Add email/Slack notifications
- [ ] Test 7-day scheduled runs (cron job)
- [ ] Document API setup for Bloomberg/Refinitiv
- [ ] Build historical archive search

**Target: System ready for daily 7 AM production run with reliable data**

---

## Summary Table

| Aspect | Status | Severity | Time to Fix |
|--------|--------|----------|-------------|
| Execution | ✅ Works | — | — |
| FX Data | ✅ Works | — | — |
| News Data | ❌ Broken | CRITICAL | 5 min (install) + 30 min (implement) |
| BSE/NSE Filings | ❌ Stubbed | CRITICAL | 15 min (patch) or 2 hrs (real scraper) |
| Earnings Calendar | ❌ Stubbed | CRITICAL | 15 min (hardcode) + 1 hr (real) |
| Brief Generation | ❌ Template | CRITICAL | 1.5 hours |
| Causal Analysis | ⚠️ Generic | MAJOR | 45 min |
| Materiality Scoring | ✅ Works | — | — |
| Watchlist Filtering | ⚠️ Loaded but ignored | MAJOR | 15 min |
| Data Caching | ✅ Works | — | — |
| Logging | ✅ Works | — | — |

---

## Verdict

**Status: NOT READY FOR PRODUCTION**

The system has excellent architecture and the right components, but critical functionality is stubbed out or non-functional:
- 87.5% of data sources are mocks (7/8 fetchers)
- Brief generator is a template, not dynamic
- No real filings/earnings/commodities/indices displayed
- Causal analysis is boilerplate

**What works:**
- FX rates (one source)
- Architecture/pipeline structure
- Logging/caching infrastructure
- Materiality scoring algorithm

**What's broken:**
- Everything else in terms of actual data delivery

**Confidence for daily use: 25%**

**Time to production: 2-3 days if you accept "honest placeholders" for missing APIs, or 2-3 weeks if you want real scrapers/APIs**

---

**Audit conducted:** 2026-05-13  
**Auditor:** Automated QA system + code inspection  
**Next steps:** Prioritize Phase 1 fixes before scheduling daily runs
