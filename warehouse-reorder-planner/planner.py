import csv
from pathlib import Path

FIELDS = ("stock_on_hand", "daily_demand", "lead_time_days", "safety_stock")


def plan(stock_on_hand, daily_demand, lead_time_days, safety_stock):
    reorder_point = daily_demand * lead_time_days + safety_stock
    return reorder_point, stock_on_hand <= reorder_point


def main():
    source = Path(__file__).with_name("inventory.csv")
    with source.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        print(f"{'SKU':<12} {'On hand':>8} {'Reorder point':>14}  Action")
        for row in reader:
            values = [int(row[field]) for field in FIELDS]
            point, should_order = plan(*values)
            action = "REORDER" if should_order else "HOLD"
            print(f"{row['sku']:<12} {values[0]:>8} {point:>14}  {action}")


if __name__ == "__main__":
    main()
