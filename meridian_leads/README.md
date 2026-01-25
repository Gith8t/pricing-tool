# Meridian Lead Finder

A comprehensive lead generation and outreach system for Meridian Accounting and Advisory Services, specializing in bookkeeping for real estate investors.

## Features

- **Multi-Platform Lead Scraping**
  - Reddit (r/realestateinvesting, r/landlords, etc.)
  - BiggerPockets Forums
  - LinkedIn Sales Navigator CSV Import
  - Google Alerts Email Parser

- **Intelligent Lead Processing**
  - Pain Point Classification (7 categories)
  - Lead Scoring Algorithm (0-100)
  - Geographic and Portfolio Size Detection

- **Automated Outreach**
  - Platform-Specific Message Templates
  - Personalized Value Tips by Pain Point
  - Follow-up Sequence Engine (Day 0, 3, 7, 14, 30)

- **Dashboard & Reporting**
  - Streamlit Web Dashboard
  - CLI Reports and Exports
  - CSV Export for All Data

## Installation

```bash
# Navigate to the project directory
cd meridian_leads

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Initialize database (automatic on first run)
python main.py --daily
```

## Configuration

Edit `config.yaml` to configure:

1. **API Keys** - Reddit credentials (required for live scraping)
2. **Company Info** - Calendly link, email signature
3. **Keywords** - Search terms for finding leads
4. **Scoring Weights** - Adjust lead scoring criteria

### Reddit API Setup

1. Go to https://www.reddit.com/prefs/apps
2. Create a new app (script type)
3. Copy client_id and client_secret
4. Update `config.yaml`:

```yaml
api_keys:
  reddit:
    client_id: "your_client_id"
    client_secret: "your_client_secret"
    user_agent: "MeridianLeadFinder/1.0 by YourUsername"
```

## Usage

### Daily Workflow (Recommended)

Run once daily to scrape all platforms and generate outreach:

```bash
python main.py --daily
```

This will:
1. Scrape all platforms for new posts (last 24 hours)
2. Classify leads by pain point
3. Score leads (1-100)
4. Save to database
5. Generate messages for high-priority leads
6. Identify follow-ups due today
7. Display daily digest

### Scrape Only

Collect leads without generating messages:

```bash
python main.py --scrape-only
```

### View Weekly Report

```bash
python main.py --report
```

### Export Data

```bash
# Export all leads
python main.py --export

# Export outreach queue
python main.py --export-queue
```

### Import LinkedIn CSV

```bash
python main.py --import-linkedin sales_navigator_export.csv
```

### Launch Dashboard

```bash
python main.py --dashboard
```

The Streamlit dashboard will open at http://localhost:8501

## Lead Scoring

Leads are scored 0-100 based on:

| Factor | Max Points | Criteria |
|--------|------------|----------|
| Portfolio Size | 30 | 1-4 units: 10, 5-10: 20, 11+: 30 |
| Urgency | 30 | Tax deadline, ASAP, IRS mentions |
| Budget Signals | 20 | Professional titles, willingness to pay |
| Geography | 10 | Minnesota: 10, Midwest: 5 |
| Engagement | 10 | High upvotes/replies |

**Priority Tiers:**
- 70+: HIGH (immediate outreach)
- 50-69: MEDIUM
- 30-49: LOW
- <30: VERY LOW

## Pain Point Categories

| Category | Description | Keywords |
|----------|-------------|----------|
| MESS | Books are a disaster | behind, cleanup, catch up, shoebox |
| SCALING | Outgrowing capacity | too many properties, can't keep up |
| SOFTWARE | Integration issues | QuickBooks, AppFolio, sync |
| TAX_PANIC | Tax deadline stress | tax season, April, deadline |
| FIRING | Lost accountant | CPA dropped me, retired, replacing |
| DIY_TIRED | Doing it myself | spending weekends, hate doing |
| COMPLIANCE | IRS issues | audit, penalty, IRS letter |

## Follow-up Sequence

| Day | Action |
|-----|--------|
| 0 | Initial personalized outreach |
| 3 | First follow-up with additional value |
| 7 | Share relevant content piece |
| 14 | Direct question approach |
| 30 | Add to newsletter, stop direct outreach |

## Project Structure

```
meridian_leads/
├── scrapers/
│   ├── reddit.py           # Reddit scraper (PRAW)
│   ├── biggerpockets.py    # BiggerPockets forum scraper
│   ├── linkedin_import.py  # LinkedIn CSV importer
│   └── google_alerts.py    # Google Alerts parser
├── processing/
│   ├── classifier.py       # Pain point classifier
│   └── scorer.py           # Lead scoring algorithm
├── outreach/
│   ├── message_generator.py # Outreach message templates
│   └── followup_engine.py  # Follow-up sequence manager
├── database/
│   ├── models.py           # SQLAlchemy models
│   └── db_utils.py         # Database utilities
├── dashboard/
│   └── app.py              # Streamlit dashboard
├── config.yaml             # Configuration file
├── main.py                 # CLI entry point
├── requirements.txt        # Dependencies
└── README.md               # This file
```

## Database

SQLite database with tables:
- **leads** - All lead information
- **outreach** - Messages sent to leads
- **daily_digest** - Daily statistics
- **scraping_log** - Scraping run history

## Tips for Best Results

1. **Configure Reddit API** - Live scraping yields best results
2. **Run Daily** - Catch leads while they're fresh
3. **Customize Keywords** - Add industry-specific terms
4. **Follow Up** - Use the sequence consistently
5. **Track Responses** - Update status when leads reply

## Support

For issues or feature requests, contact Meridian Accounting and Advisory Services.

---

**Meridian Accounting and Advisory Services, LLC**
*Specialized Bookkeeping for Real Estate Investors*
Brooklyn Park, Minnesota | Serving Clients Nationwide
