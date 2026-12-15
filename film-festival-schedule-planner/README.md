# Film Festival Schedule Planner

Plan a day at a film festival by choosing the largest possible number of screenings without time conflicts. The CSV contains six fictional screenings.

## Run

From this folder, run `py schedule.py` on Windows or `python3 schedule.py` on macOS or Linux. No extra packages are required.

## How it works

The script sorts screenings by finish time and repeatedly picks the next one that starts after or exactly when the last selection ends. Picking the earliest finish leaves at least as much room for later screenings as any other compatible choice. Repeating that choice maximizes the number of screenings.

The sample selects Animation Shorts, Student Showcase, Director Q&A, and Afternoon Shorts, for a total of four. Starting with Opening Feature would fit only two in this sample.

Edit `screenings.csv` to try other schedules. Use same-day local times in 24-hour HH:MM format and keep the header. The planner assumes zero travel time and treats every screening as equally valuable.
