[README.md](https://github.com/user-attachments/files/28088388/README.md)
# Starlink Data Usage Webscraper

A Python webscraper that extracts **daily data usage (GB)** from a saved Starlink account page and exports it to a CSV file, with an optional chart generator for visualization.

---

## Files

| File | Description |
|------|-------------|
| `scrape_starlink.py` | Main scraper — extracts data from HTML → CSV |
| `chart_starlink.py` | Chart generator — reads CSV → PNG chart |
| `requirements.txt` | Python dependencies |
| `starlink_data_usage.csv` | Sample output CSV |
| `starlink_usage_chart.png` | Sample output chart |

---

## Setup

```bash
# 1. Clone the repo
git clone https://github.com/Harvee-afk/starlink-webscrape.git
cd starlink-webscrape

# 2. Install dependencies
pip install -r requirements.txt

# 3. Place your saved Starlink HTML file in the same folder
```

---

## How to Use

### Step 1 — Scrape the HTML

```bash
python scrape_starlink.py
```

The script will:
- Auto-detect any `.html` files in the folder
- Ask you to select which file to scrape
- Output `starlink_data_usage.csv`

**Example terminal output:**
```
Found files:
  [1] Starlink.html
  [0] Process All

Select a file to scrape: 1

Processing: Starlink.html
   -> Billing cycle start: April 17, 2026

CSV saved to: starlink_data_usage.csv
Total Usage: 459.0 GB
Done.
```

### Step 2 — Generate Charts (optional)

```bash
python chart_starlink.py
```

Produces `starlink_usage_chart.png` with:
- **Daily bar chart** — usage per day with peak highlighted
- **Cumulative line chart** — running total over the billing period

---

## Output Format

**`starlink_data_usage.csv`**

| Date | Data Usage (GB) |
|------|----------------|
| 04/17/2026 | 22.83 |
| 04/18/2026 | 18.45 |
| 04/19/2026 | 9.46 |
| ... | ... |
| 05/16/2026 | 28.83 |
| | |
| Total Usage | 459.0 |

---

## How It Works

The Starlink dashboard renders a MUI bar chart as an inline SVG. The scraper:

1. Parses the HTML with **BeautifulSoup**
2. Finds all `MuiBarElement-series-y_0` rect elements (one per day)
3. Reads the total GB displayed on the page
4. Converts bar pixel heights to GB values using the total as a scale factor
5. Detects the billing cycle month and year from the page
6. Anchors dates to the **17th of the billing month** (cycle start)
7. Exports everything to CSV

---

## Dependencies

- `beautifulsoup4` — HTML parsing
- `lxml` — fast HTML parser backend
- `matplotlib` — chart generation (only needed for `chart_starlink.py`)
