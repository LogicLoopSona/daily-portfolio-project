# Newsletter Signup Funnel

Compare how often visitors sign up for a newsletter after arriving through different marketing channels. The project uses SQLite SQL, a small Python runner, and fictional web events.

## Run

From this folder, run `py run_report.py` on Windows or `python3 run_report.py` on macOS or Linux. Python 3 includes SQLite and all other dependencies.

## How it works

- The query finds the first visit for each visitor and channel.
- `EXISTS` counts each visitor at most once per channel, even with duplicate signup events. A qualifying signup must occur at or after the first visit in that channel.
- The conversion rate is signups divided by unique visitors in each channel. A visitor with visits in multiple channels can appear in each channel's denominator. This is a per-channel measure with no conversion time limit.

Timestamps in the sample use a consistent `YYYY-MM-DD HH:MM` format and one time zone. Channels with no visits are excluded.

| Channel | Visitors | Signups | Conversion |
|---|---:|---:|---:|
| Direct | 1 | 0 | 0.0% |
| Search | 2 | 1 | 50.0% |
| Social | 2 | 1 | 50.0% |
