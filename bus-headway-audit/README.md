# Bus Headway Audit

A Python command-line tool that helps transit planners spot uneven gaps between bus departures. The fictional sample includes three routes at one stop.

## Run

Run `py audit.py` on Windows or `python3 audit.py` on macOS or Linux from this folder. No additional packages are required.

To flag gaps longer than 10 minutes, run `py audit.py --threshold 10`. To load your own CSV, pass its path as the first argument.

## Features

- Sorts departures by time within each route and computes gaps between consecutive departures.
- Reports the median gap, longest gap, and count above the selected threshold.
- Displays N/A when a route has only one departure.

Use one service day, direction, and stop per CSV, with columns `route` and `departure`. Enter local times in 24-hour HH:MM format. Each row should represent a distinct departure.

In the sample, Route A has a median gap of 10 minutes and a longest gap of 25 minutes. One gap exceeds the default 15-minute threshold.
