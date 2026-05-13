# Jay Market Intelligence OS

A self-contained daily market intelligence system for professional equity research analysts covering Indian and global markets. Designed for speed, precision, and source discipline.

---

## Repository Structure

```
jay-market-intelligence-os/
├── README.md                        # This file
├── watchlists/
│   ├── coverage.csv                 # Your personal stock coverage universe
│   └── global_watchlist.csv         # Global assets monitored daily (indices, FX, rates, commodities)
├── sources/
│   └── sources.yml                  # Curated source registry, tiered by reliability
├── prompts/
│   ├── morning_7am.md               # 7am IST: India pre-market open briefing
│   └── night_10pm.md                # 10pm IST: Global close + tomorrow setup briefing
└── outputs/
    └── daily_briefs/                # Save generated briefs here (YYYY-MM-DD_AM.md / PM.md)
```

---

## How the System Works

### Step 1 — Define Your Universe
- `watchlists/coverage.csv`: Your stock coverage list with key drivers, peers, and sensitivities.
- `watchlists/global_watchlist.csv`: The macro/global asset layer — indices, FX, rates, commodities.

### Step 2 — Know Your Sources
- `sources/sources.yml`: Every source ranked by reliability tier. Never conflate a SEBI filing with a Telegram rumor.

### Step 3 — Run Your Daily Prompts
- Open Claude (claude.ai or Claude Code).
- Open `prompts/morning_7am.md` or `prompts/night_10pm.md`.
- Paste the prompt, then paste the raw data you have collected (market data, headlines, filings).
- Claude will generate a structured brief — and will explicitly flag anything it cannot verify.

### Step 4 — Save Your Output
- Save generated briefs to `outputs/daily_briefs/` using the naming convention:
  - `YYYY-MM-DD_AM.md` for morning briefs
  - `YYYY-MM-DD_PM.md` for night briefs

---

## Daily Workflow

| Time (IST) | Action |
|---|---|
| 6:45 AM | Pull GIFT Nifty, US overnight close, Asian pre-open data |
| 7:00 AM | Run `morning_7am.md` prompt with collected data |
| 9:15 AM | India market opens — compare to brief, note divergences |
| 3:30 PM | India market closes — note sector performance |
| 9:15 PM | Pull US market midday status, European close |
| 10:00 PM | Run `night_10pm.md` prompt with collected data |

---

## Materiality Classification Framework

Every item in every brief is tagged:

| Tier | Label | Criteria | Action |
|---|---|---|---|
| 1 | `[T1-HIGH]` | Direct P&L impact: policy action, M&A, guidance revision, management change, block deal >1% float, regulatory order | Act / escalate |
| 2 | `[T2-MED]` | Sector trend, analyst revision, commodity move >2%, FII/DII flow, macro data surprise | Monitor / note |
| 3 | `[T3-LOW]` | Background color, thematic narrative, social chatter | Context only |

---

## Source Reliability Hierarchy

Every cited item must carry its source tier:

| Tier | Label | Examples |
|---|---|---|
| Official | `[OFFICIAL]` | BSE/NSE filings, SEBI orders, RBI circulars, company press releases, exchange notifications |
| Verified News | `[VERIFIED]` | Bloomberg, Reuters, ET, Mint, Business Standard — with byline and date |
| Unverified | `[UNVERIFIED — LEAD ONLY]` | Twitter/X, Telegram channels, Reddit, anonymous sources |

**Rule**: Claude will never treat `[UNVERIFIED]` items as fact. They appear only as leads requiring confirmation.

---

## Hallucination Prevention Policy

The prompts instruct Claude to:
- Only use data explicitly provided in the input.
- State `[DATA NOT PROVIDED]` for any field where input was absent.
- Never invent price levels, filing details, or company statements.
- Cite every factual claim with source + date.
- Flag contradictions between sources explicitly.

---

## Customization Guide

| File | What to Customize |
|---|---|
| `watchlists/coverage.csv` | Add/remove stocks, update key drivers, adjust coverage priority |
| `watchlists/global_watchlist.csv` | Add assets relevant to your sector coverage |
| `sources/sources.yml` | Add niche sources for your sectors (e.g., auto trade journals, pharma USFDA feeds) |
| `prompts/morning_7am.md` | Add sector-specific watchlist rows, adjust output section order |
| `prompts/night_10pm.md` | Add US earnings names relevant to your coverage |

---

## Important Disclaimers

- This system is for **research and informational purposes only**.
- All AI-generated output must be **verified against primary sources** before use in client-facing work.
- Never act on `[UNVERIFIED]` items without independent confirmation.
- This system contains no API keys, credentials, or automated data pipelines — it is a **prompt + workflow framework**.
