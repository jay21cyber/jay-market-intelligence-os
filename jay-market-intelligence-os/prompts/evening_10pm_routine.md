# Claude Routine: Jay 10PM Evening Market Wrap

**Trigger:** 10:00 PM Asia/Kolkata (4:30 PM UTC) on weekdays

**Purpose:** Post-market analysis and positioning for next trading day.

---

## Routine Command

```bash
cd /path/to/jay-market-intelligence-os && python src/main.py --mode evening
```

*(Note: Evening mode to be implemented — currently runs same as morning)*

---

## What This Routine Will Do (Future)

1. **Fetch end-of-day market data:**
   - India market close (NSE/BSE volumes, breadth, sectors)
   - US pre-market (likely bias for next day)
   - Global overnight developments

2. **Analyze market structure:**
   - Which sectors over/underperformed
   - FII/DII flows (provisional)
   - Volatility metrics (India VIX, skew)
   - Earnings surprises/reactions

3. **Update coverage thesis:**
   - Which stocks gained/lost conviction
   - Relative strength vs. sector
   - New risks identified
   - Confirmation on prior hypotheses

4. **Outputs:**
   - `outputs/daily_briefs/YYYY-MM-DD_evening_wrap.md`
   - Key learnings vs. morning brief assumptions
   - Overnight geopolitical/macro watch

---

## Expected Evening Brief Structure

```
# Jay Evening Market Wrap: 2026-05-13

## Market Close Summary
- NSE 50/100 performance
- Bank Nifty movement
- Breadth (advance/decline)
- Top/bottom performers by sector

## Sector Analysis
- Which sectors led/lagged
- Key movers (> 3%) with reasons
- Relative strength vs. indices

## Coverage Universe Performance
- Your companies' gains/losses
- Over/underperformance vs. peers
- Management commentary during day
- Institutional activity (block deals, F&O)

## Morning Thesis vs. Reality
- Which predictions were correct
- What surprised (in what direction)
- Conviction changes

## Global Overnight Risk
- Geopolitical (conflicts, policy changes)
- Commodity moves (crude, metals)
- Central bank commentary
- US pre-market indication

## What Changed Since Morning
- New filings
- Updated earnings estimates
- Technical breaks (support/resistance)
- Positioning shifts

## Overnight Watchlist
- Events in next 12 hours to monitor
- Key data releases (India/global)
- Earnings calls/presentations
- Geopolitical risks

## Tomorrow's Setup
- Expected market tone
- Key catalysts
- Position adjustments to consider
```

---

## Current Status

The pipeline is configured for morning (7 AM) briefings. Evening mode will be added in next iteration with:
- End-of-day market data aggregation
- Peer comparison framework
- Thesis validation metrics
- Overnight global macro watch

---

## How to Use Now

Run the same pipeline at 10 PM to get an updated briefing with:
- Any new filings filed post-market
- Evening news (US market open)
- Upcoming earnings/events for next day

```bash
python src/main.py
```

The system will generate `outputs/daily_briefs/YYYY-MM-DD_morning_brief.md` with evening data integrated.

---

**Linking 7AM + 10PM routines:**

Compare the two briefs to see:
1. What predictions held up
2. What data surprised
3. How thesis evolved through the day
4. What to focus on tomorrow

This creates a continuous intelligence loop:
```
7AM Brief → Trading Day → 10PM Wrap → Thesis Update → 7AM Brief (next day)
```

---

See `morning_7am_routine.md` for full pipeline documentation.
