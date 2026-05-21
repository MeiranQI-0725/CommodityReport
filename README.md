# CommodityReport 📊

**AI-powered morning briefing for precious metals, commodities & crude oil markets.**

Built for the [OpenClaw](https://openclaw.ai) agent platform. Fetches Chinese financial news, uses LLM to filter and analyze gold/silver/commodities/crude oil headlines, and generates structured reports with price impact assessment.

## Features

- 📡 Fetches real-time news from [Yicai (第一财经)](https://www.yicai.com) public API
- 🤖 Uses LLM to filter, classify, and analyze market impact
- 📊 Generates **JSON**, **Excel** (all items), and **Markdown** (top 10) reports
- 📬 Sends email reports with attachments via SMTP
- ⏰ Supports daily cron scheduling at 08:00 CST

## Time Window

The report uses a **fixed daily window** — capturing news from market close to pre-market open:

```
Window Start: Previous day 15:00 CST
Window End:   Today 08:00 CST
```

This ensures consistent coverage regardless of when the skill is manually triggered.

## Coverage

### Assets
| Asset | Symbol |
|-------|--------|
| Gold | gold |
| Silver | silver |
| Crude Oil | crude_oil |
| Copper | copper |
| USD Index | usd_index |
| Bond Yield | bond_yield |

### Topics
- Precious metals (gold, silver)
- Crude oil & energy
- Industrial commodities
- Federal Reserve & interest rates
- Inflation (CPI, PPI, NFP)
- Geopolitical risks & safe-haven flows
- USD & bond market dynamics

## Output

| File | Description |
|------|-------------|
| `data/commodity_news.json` | Full structured analysis results |
| `output/commodity_news_YYYYMMDD.xlsx` | Excel report (all relevant news) |
| `output/morning_brief_YYYYMMDD.md` | Top-10 morning brief |

### Analysis Fields

Each news item is structured with:

| Field | Description |
|-------|-------------|
| `impact_direction` | bullish / bearish / neutral / mixed |
| `impact_strength` | high / medium / low |
| `confidence` | high / medium / low |
| `region` | domestic / international |
| `category` | gold / silver / crude_oil / macro / geopolitics / usd_rates / commodities |
| `related_assets` | Which assets are affected |
| `reason` | Analysis rationale |
| `risk_note` | Key risks to watch |

## How It Works

```
Trigger (manual or 08:00 cron)
  → Fetch news from Yicai API (paginated, page by page)
  → Filter within time window [T-1 15:00 — T 08:00]
  → LLM selects relevant news (gold, silver, commodities, geopolitics, etc.)
  → LLM analyzes impact direction & strength
  → Save structured JSON
  → Generate Excel (all items) + Markdown brief (top 10)
  → Send email (if recipient configured)
```

## Quick Start

### Prerequisites

```bash
pip install -r requirements.txt
```

### Configuration

Create a `.env` file:

```env
SMTP_SERVER=smtp.163.com
SMTP_PORT=465
SMTP_USER=your_email@163.com
SMTP_PASSWORD=your_smtp_password
MAIL_FROM_NAME=CommodityReport
DEFAULT_MAIL_TO=recipient@example.com
```

### Run

```bash
# Generate report
python3 scripts/generate_outputs.py --use_demo_news false --output_format excel_markdown

# Send email
python3 scripts/send_email.py --to recipient@example.com
```

### OpenClaw Skill

To schedule daily at 08:00 CST:

```bash
# Within the skill, the cron job runs automatically
# Or trigger manually via OpenClaw
```

## Tech Stack

- **Python** (pandas, openpyxl, smtplib)
- **OpenClaw Agent Skills Framework**
- **LLM** (DeepSeek / Claude)
- **SMTP** email delivery

## Project Structure

```
commodityreport/
├── SKILL.md                    # Skill documentation
├── manifest.json               # Skill manifest
├── requirements.txt            # Python dependencies
├── .env                        # SMTP config (gitignored)
├── .gitignore
├── data/
│   ├── commodity_news.json     # Latest analysis results
│   └── demo_news.json          # Demo data (fallback)
├── output/                     # Generated reports (gitignored)
├── scripts/
│   ├── generate_outputs.py     # Excel + Markdown generator
│   └── send_email.py           # Email sender
├── prompts/
│   ├── news_filter.md          # LLM filter prompt
│   ├── news_extract.md         # LLM extraction prompt
│   ├── impact_analyze.md       # LLM impact analysis prompt
│   └── report_generation.md    # LLM report prompt
└── rules/
    ├── fallback_rules.md       # Fallback strategy
    └── report_rules.md         # Report generation rules
```

## ⚠️ Disclaimer

**This tool is for educational and experimental purposes only.**

- It does **not** provide investment advice.
- It does **not** execute trades.
- All analysis indicates **possible** impact directions based on news text, not price predictions.
- Output is for market observation and course demonstration use only.

## License

MIT
