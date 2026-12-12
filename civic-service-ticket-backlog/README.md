# Civic Service Ticket Backlog

This beginner SQL project summarizes a synthetic civic help desk's tickets. It shows which categories have the most open tickets and how long closed tickets took to resolve.

## Run it

Open a terminal in this folder and run `py run_report.py` on Windows or `python3 run_report.py` on macOS or Linux. It uses Python 3 and its built-in SQLite module, with no package installation required.

## How it works

- `tickets.csv` contains seven fictional tickets. A blank closing date represents an open ticket.
- `run_report.py` imports the CSV into an in-memory SQLite database.
- `report.sql` groups tickets by category, counts open tickets with a conditional sum, and averages calendar days to close. Open tickets have no close duration and are excluded from that average. A category with no closed tickets displays N/A.

| Category | Tickets | Open | Avg close (days) |
|---|---:|---:|---:|
| Waste | 3 | 2 | 1.0 |
| Streetlights | 2 | 1 | 2.0 |
| Roads | 2 | 0 | 8.0 |

Try clearing both road tickets' closing dates in the CSV and rerunning the report to see how a category with no resolved tickets is represented.
