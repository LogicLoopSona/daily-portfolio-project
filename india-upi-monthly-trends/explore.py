import calendar
import csv
from datetime import date
from decimal import Decimal
from pathlib import Path


def load_months(path):
    months = {}
    with path.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            month = date.fromisoformat(f"{row['month']}-01")
            volume = Decimal(row["volume_million"])
            if month in months or not volume.is_finite() or volume <= 0:
                raise ValueError(f"Duplicate month or invalid volume: {row['month']}")
            months[month] = volume
    return sorted(months.items())


def month_number(month):
    return month.year * 12 + month.month


def percentage_change(current, previous):
    return (current / previous - 1) * 100


def main():
    rows = load_months(Path(__file__).with_name("upi_monthly.csv"))
    print("Month    Volume (M)  Daily avg (M)  Volume MoM  Daily avg MoM")
    previous = None
    for month, volume in rows:
        daily = volume / calendar.monthrange(month.year, month.month)[1]
        volume_change = daily_change = "N/A"
        if previous and month_number(month) - month_number(previous[0]) == 1:
            volume_change = f"{percentage_change(volume, previous[1]):+.2f}%"
            daily_change = f"{percentage_change(daily, previous[2]):+.2f}%"
        print(f"{month:%Y-%m} {volume:>11,.2f} {daily:>14,.2f} "
              f"{volume_change:>11} {daily_change:>14}")
        previous = month, volume, daily


if __name__ == "__main__":
    main()
