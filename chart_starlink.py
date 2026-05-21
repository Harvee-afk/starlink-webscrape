"""
Starlink Data Usage Chart Generator
-------------------------------------
Reads the starlink_data_usage.csv produced by scrape_starlink.py
and generates two charts:

  1. Daily bar chart   — usage per day
  2. Cumulative line chart — running total over the period

Usage:
    python chart_starlink.py
    python chart_starlink.py --input starlink_data_usage.csv
    python chart_starlink.py --output my_chart.png
"""

import argparse
import csv
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.ticker as ticker


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def parse_args():
    parser = argparse.ArgumentParser(description="Generate charts from Starlink usage CSV.")
    parser.add_argument("--input",  "-i", default="starlink_data_usage.csv",
                        help="Input CSV file (default: starlink_data_usage.csv)")
    parser.add_argument("--output", "-o", default="starlink_usage_chart.png",
                        help="Output chart image (default: starlink_usage_chart.png)")
    return parser.parse_args()


def load_csv(filepath: str):
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {filepath}")
    dates, values = [], []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not row.get("Date") or not row.get("Data Usage (GB)"):
                continue
            try:
                dates.append(datetime.strptime(row["Date"].strip(), "%m/%d/%Y"))
                values.append(float(row["Data Usage (GB)"]))
            except:
                pass
    return dates, values


# ---------------------------------------------------------------------------
# Chart
# ---------------------------------------------------------------------------

def make_charts(dates, values, output_path: str):
    cumulative = []
    running = 0
    for v in values:
        running += v
        cumulative.append(running)

    total   = sum(values)
    average = total / len(values)
    peak_val = max(values)
    peak_date = dates[values.index(peak_val)]

    # ── colour palette ──────────────────────────────────────────────────────
    BG      = "#0d1117"   # dark background (matches Starlink dashboard)
    PANEL   = "#161b22"
    BAR     = "#ffffff"
    LINE    = "#58a6ff"
    ACCENT  = "#f78166"
    TEXT    = "#e6edf3"
    SUBTEXT = "#8b949e"
    GRID    = "#21262d"

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 9),
                                   facecolor=BG, gridspec_kw={"hspace": 0.45})

    for ax in (ax1, ax2):
        ax.set_facecolor(PANEL)
        ax.tick_params(colors=TEXT, labelsize=9)
        ax.xaxis.label.set_color(TEXT)
        ax.yaxis.label.set_color(TEXT)
        ax.title.set_color(TEXT)
        for spine in ax.spines.values():
            spine.set_edgecolor(GRID)

    # ── Chart 1 : Daily bar chart ────────────────────────────────────────────
    bar_colors = [ACCENT if v == peak_val else BAR for v in values]
    bars = ax1.bar(dates, values, color=bar_colors, width=0.7, zorder=2)

    ax1.axhline(average, color=LINE, linewidth=1.2, linestyle="--", zorder=3,
                label=f"Daily avg: {average:.1f} GB")
    ax1.set_title("Daily Data Usage", fontsize=13, fontweight="bold", pad=10)
    ax1.set_ylabel("GB", fontsize=10)
    ax1.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.0f GB"))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax1.xaxis.set_major_locator(mdates.DayLocator(interval=3))
    ax1.yaxis.grid(True, color=GRID, linewidth=0.6, zorder=1)
    ax1.set_axisbelow(True)
    plt.setp(ax1.xaxis.get_majorticklabels(), rotation=35, ha="right")
    legend = ax1.legend(fontsize=9, facecolor=PANEL, edgecolor=GRID,
                        labelcolor=TEXT)

    # annotate peak bar
    ax1.annotate(f"Peak\n{peak_val:.1f} GB",
                 xy=(peak_date, peak_val),
                 xytext=(0, 8), textcoords="offset points",
                 ha="center", fontsize=8, color=ACCENT, fontweight="bold")

    # stats box
    stats = (f"Total: {total:.1f} GB    "
             f"Avg: {average:.1f} GB/day    "
             f"Peak: {peak_val:.1f} GB ({peak_date.strftime('%b %d')})")
    ax1.text(0.5, -0.22, stats, transform=ax1.transAxes,
             ha="center", fontsize=9, color=SUBTEXT)

    # ── Chart 2 : Cumulative line chart ──────────────────────────────────────
    ax2.fill_between(dates, cumulative, color=LINE, alpha=0.15, zorder=1)
    ax2.plot(dates, cumulative, color=LINE, linewidth=2, zorder=2)
    ax2.scatter(dates, cumulative, color=LINE, s=20, zorder=3)

    ax2.set_title("Cumulative Data Usage", fontsize=13, fontweight="bold", pad=10)
    ax2.set_ylabel("GB", fontsize=10)
    ax2.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.0f GB"))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax2.xaxis.set_major_locator(mdates.DayLocator(interval=3))
    ax2.yaxis.grid(True, color=GRID, linewidth=0.6, zorder=0)
    ax2.set_axisbelow(True)
    plt.setp(ax2.xaxis.get_majorticklabels(), rotation=35, ha="right")

    # annotate final cumulative value
    ax2.annotate(f"{cumulative[-1]:.1f} GB total",
                 xy=(dates[-1], cumulative[-1]),
                 xytext=(-60, -15), textcoords="offset points",
                 fontsize=9, color=LINE, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=LINE, lw=1))

    # ── Figure title ─────────────────────────────────────────────────────────
    date_range = f"{dates[0].strftime('%B %d')} – {dates[-1].strftime('%B %d, %Y')}"
    fig.suptitle(f"Starlink Residential Data Usage  ·  {date_range}",
                 fontsize=15, fontweight="bold", color=TEXT, y=0.98)

    plt.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=BG)
    print(f"Chart saved to: {Path(output_path).resolve()}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    args = parse_args()
    print(f"Loading CSV from: {args.input}")
    dates, values = load_csv(args.input)
    print(f"  {len(dates)} days loaded  ({dates[0].date()} → {dates[-1].date()})")
    make_charts(dates, values, args.output)
    print("Done.")


if __name__ == "__main__":
    main()
