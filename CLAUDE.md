# CLAUDE.md - AI Assistant Guide

## Project Overview

**stocks-screener** is an automated small-cap stock screener for Japanese equities. It implements the "Kiyohara rules" (清原ルール) investment screening criteria to identify undervalued stocks from the Tokyo Stock Exchange. The system runs daily via GitHub Actions and sends results to Slack.

## Repository Structure

```
stocks-screener/
├── .github/
│   └── workflows/
│       └── screener.yml       # CI/CD workflow (daily scheduled run)
├── CLAUDE.md                  # This file - AI assistant guide
├── README.md                  # Project description
├── requirements.txt           # Python dependencies
├── tickers.csv                # Stock ticker list (4,415 Japanese stocks)
├── usc_screener.py            # Original screener (deprecated)
└── usc_screener (1).py        # Active screener script with rate limiting
```

## Technology Stack

- **Language:** Python 3.12
- **Dependencies:**
  - `pandas` - Data manipulation and CSV handling
  - `yfinance` - Yahoo Finance API for stock data
  - `python-dotenv` - Environment variable management
  - `requests` - HTTP library
- **CI/CD:** GitHub Actions
- **Notifications:** Slack webhooks

## Key Files

### `usc_screener (1).py` (Main Script)

The active screener script that processes all tickers. Key components:

**Screening Constants (lines 3-6):**
- `PER_MAX = 10` - Maximum P/E ratio
- `MCAP_MAX = 50_000_000_000` - Maximum market cap (50 billion JPY)
- `NETCASH_RATIO_MIN = 1` - Minimum net cash ratio

**Key Functions:**
- `passes(info)` (line 9) - Evaluates if a stock meets all three Kiyohara rules
- `safe_get_info(ticker)` (line 28) - Fetches stock data with rate-limit retry logic
- `main()` (line 40) - Main execution loop with 1-second cooldown between API calls

### `tickers.csv`

Contains 4,415 Japanese stock tickers in Tokyo Stock Exchange format (e.g., `1301.T`, `9997.T`).

### `.github/workflows/screener.yml`

GitHub Actions workflow configuration:
- **Schedule:** Daily at 20:15 JST (11:15 UTC)
- **Manual trigger:** Available via `workflow_dispatch`
- **Environment:** Ubuntu latest with Python 3.12
- **Secret:** `SLACK_WEBHOOK` for notifications

## Screening Rules (Kiyohara Rules)

A stock passes screening if ALL conditions are met:

1. **P/E Ratio:** `trailingPE <= 10`
2. **Market Cap:** `marketCap < 50,000,000,000` (50 billion JPY)
3. **Net Cash Ratio:** `(totalCash - totalDebt) / marketCap >= 1`

## Development Workflow

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the screener
python "usc_screener (1).py"
```

### Testing Changes

1. Make changes to `usc_screener (1).py`
2. Test locally with a subset of tickers if needed
3. Commit and push to trigger CI or run manually via workflow_dispatch

### CI/CD Pipeline

The workflow runs automatically:
1. Checks out the repository
2. Sets up Python 3.12
3. Installs dependencies from requirements.txt
4. Executes the screener script
5. Results are sent to Slack via webhook

## Code Conventions

### Python Style

- Multiple imports on single line where concise (e.g., `import pandas as pd, yfinance as yf`)
- Comments in Japanese for domain-specific logic (清原ルール)
- Underscore separators for large numbers (`50_000_000_000`)
- f-strings for output formatting

### Error Handling

- Rate limit detection with retry logic (2 attempts, 3-second delay)
- Graceful handling of missing/invalid data fields
- Type conversion with try/except for API response fields

### API Rate Limiting

- 1-second cooldown between API requests (`time.sleep(1)`)
- Automatic retry on rate limit errors with 3-second delay
- Maximum 2 retry attempts before skipping a ticker

## Output Format

**With hits:**
```
[YYYY-MM-DD] Hits (N)
TICKER1    Company Name 1
TICKER2    Company Name 2
```

**No hits:**
```
[YYYY-MM-DD] No hits
```

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `SLACK_WEBHOOK` | Slack incoming webhook URL for notifications | Yes (in CI) |

## Common Tasks for AI Assistants

### Adding New Screening Rules

1. Add constant at top of `usc_screener (1).py` (lines 3-6)
2. Add condition to `passes()` function (line 26)
3. Ensure the new field is available in yfinance API response

### Modifying Ticker List

Edit `tickers.csv` - single column with header "ticker", one ticker per line in format `XXXX.T`

### Adjusting Rate Limits

- Cooldown between requests: `time.sleep(1)` in `main()` (line 49)
- Retry delay: `time.sleep(3)` in `safe_get_info()` (line 35)
- Retry attempts: `range(2)` in `safe_get_info()` (line 30)

### Workflow Schedule

Edit cron in `.github/workflows/screener.yml` (line 4):
- Format: `minute hour day month weekday`
- Current: `15 20 * * *` (20:15 daily in UTC, which is 05:15 JST next day)

## Important Notes

1. **Active Script:** Use `usc_screener (1).py`, not `usc_screener.py`
2. **File Naming:** The space in filename is intentional - always quote in commands
3. **API Limits:** yfinance has rate limits; respect cooldowns to avoid blocks
4. **Data Source:** yfinance may have delayed or missing data for some tickers
5. **Branch Naming:** Development branches should follow `claude/` prefix convention
