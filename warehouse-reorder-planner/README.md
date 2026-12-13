# Warehouse Reorder Planner

A Python mini-project that flags warehouse items for replenishment before they run out. It reads a fictional inventory CSV and prints each SKU's stock, reorder threshold, and action.

## Run

Open a terminal in this folder. Run `py planner.py` on Windows or `python3 planner.py` on macOS or Linux. Python 3 is the only dependency.

## How the rule works

Reorder point = daily demand × supplier lead time + safety stock. The planner flags an item when stock on hand is at or below its reorder point. For PACK-01, demand is 6 units per day, delivery takes 4 days, and safety stock is 8 units. That gives a reorder point of 32 units, so 20 units on hand triggers REORDER.

Edit `inventory.csv` to try your own scenarios. Keep the headers unchanged and use nonnegative whole numbers for the four numeric fields. The model assumes steady demand and ignores orders already on the way. It recommends when to reorder. Order quantities are outside its scope.

The sample flags PACK-01 and TAPE-02. TAPE-02 sits exactly on the threshold.
