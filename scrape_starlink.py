"""
Starlink Data Usage Webscraper
-------------------------------
Extracts daily data usage (in GB) from a locally saved Starlink HTML page
and exports the results to a CSV file.

Usage:
    python scrape_starlink.py                     # auto-detects all .html files
    python scrape_starlink.py --input Starlink.html
    python scrape_starlink.py --output my_data.csv
"""

import csv
import re
import glob
import os
import argparse
from datetime import datetime, timedelta
from bs4 import BeautifulSoup

MONTH_LOOKUP = {
    'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4, 'May': 5, 'Jun': 6,
    'Jul': 7, 'Aug': 8, 'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12
}


def detect_cycle_month(soup):
    """Finds the active billing month from the page header."""
    selected_month = soup.select_one('h6[class*="1bcwr2w"]')
    if selected_month:
        label = selected_month.get_text(strip=True)
        return MONTH_LOOKUP.get(label, datetime.now().month)
    return datetime.now().month


def detect_year(all_p):
    """Scans paragraph elements for a full date to capture the year."""
    for tag in all_p:
        found = re.search(r'\d{1,2}/\d{1,2}/(\d{4})', tag.get_text())
        if found:
            return int(found.group(1))
    return datetime.now().year


def process_file(file_path):
    """Processes a single HTML file and returns (total_gb, data_rows)."""
    with open(file_path, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')

    # 1. Get Total Usage
    total_gb = 459.0
    all_p = soup.find_all('p')
    for i, p in enumerate(all_p):
        if 'Total Data Usage' in p.text:
            try:
                total_gb = float(all_p[i + 1].text.replace('GB', '').strip())
                break
            except:
                pass

    # 2. Get Bar Heights
    bars = soup.find_all('rect', class_='MuiBarElement-series-y_0')
    heights = []
    for rect in bars:
        try:
            heights.append(float(rect.get('height', 0)))
        except:
            heights.append(0.0)

    if not heights or sum(heights) == 0:
        return None, None

    gb_per_pixel = total_gb / sum(heights)

    # 3. Detect month and year
    month_number = detect_cycle_month(soup)
    detected_year = detect_year(all_p)

    # Anchor to the 17th (billing cycle start)
    start_date = datetime(detected_year, month_number, 17)
    print(f"   -> Billing cycle start: {start_date.strftime('%B %d, %Y')}")

    # 4. Map each bar to a date
    data_rows = []
    for i, h in enumerate(heights):
        date_obj = start_date + timedelta(days=i)
        data_rows.append({
            'Date': date_obj.strftime('%m/%d/%Y'),
            'GB': round(h * gb_per_pixel, 2)
        })

    return total_gb, data_rows


def parse_args():
    parser = argparse.ArgumentParser(description="Scrape daily data usage from Starlink HTML page.")
    parser.add_argument("--input",  "-i", default=None,
                        help="Path to a specific HTML file (optional)")
    parser.add_argument("--output", "-o", default="starlink_data_usage.csv",
                        help="Output CSV filename (default: starlink_data_usage.csv)")
    return parser.parse_args()


def main():
    args = parse_args()
    script_dir = os.path.dirname(os.path.abspath(__file__))

    # Find HTML files
    if args.input:
        files = [args.input]
    else:
        files = glob.glob(os.path.join(script_dir, "*.html"))

    if not files:
        print(f"Error: No .html files found in {script_dir}")
        return

    print("Found files:")
    for i, f in enumerate(files):
        print(f"  [{i + 1}] {os.path.basename(f)}")
    print("  [0] Process All")

    selection = input("\nSelect a file to scrape: ").strip()

    if selection == '0':
        chosen_files = files
    else:
        try:
            chosen_files = [files[int(selection) - 1]]
        except (ValueError, IndexError):
            print("Invalid selection.")
            return

    combined_usage = {}
    total_consumption = 0.0

    for file_path in chosen_files:
        print(f"\nProcessing: {os.path.basename(file_path)}")
        total, rows = process_file(file_path)

        if not rows:
            print("   -> Error: Could not extract data.")
            continue

        total_consumption += total
        for row in rows:
            date_key = row['Date']
            combined_usage[date_key] = combined_usage.get(date_key, 0.0) + row['GB']

    if not combined_usage:
        print("\nNo data to export.")
        return

    # Export CSV
    output_path = os.path.join(script_dir, args.output)
    with open(output_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Date', 'Data Usage (GB)'])

        ordered_dates = sorted(
            combined_usage.keys(),
            key=lambda x: datetime.strptime(x, '%m/%d/%Y')
        )

        for entry_date in ordered_dates:
            writer.writerow([entry_date, round(combined_usage[entry_date], 2)])

        writer.writerow([])
        writer.writerow(['Total Usage', round(total_consumption, 2)])

    print(f"\nCSV saved to: {output_path}")
    print(f"Total Usage: {round(total_consumption, 2)} GB")
    print("Done.")


if __name__ == '__main__':
    main()
