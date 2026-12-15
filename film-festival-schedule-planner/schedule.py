import csv
from datetime import time
from pathlib import Path


def select_screenings(screenings):
    """Return a maximum-size set of non-overlapping screenings."""
    selected = []
    available_at = time.min
    for title, start, end in sorted(screenings, key=lambda screening: screening[2]):
        if start >= available_at:
            selected.append((title, start, end))
            available_at = end
    return selected


def main():
    source = Path(__file__).with_name("screenings.csv")
    with source.open(encoding="utf-8", newline="") as file:
        screenings = []
        for row in csv.DictReader(file):
            start = time.fromisoformat(row["start"])
            end = time.fromisoformat(row["end"])
            if end <= start:
                raise ValueError(f"End must be after start for {row['title']}")
            screenings.append((row["title"], start, end))

    selected = select_screenings(screenings)
    print(f"Selected {len(selected)} of {len(screenings)} screenings")
    for title, start, end in selected:
        print(f"{start:%H:%M}–{end:%H:%M}  {title}")


if __name__ == "__main__":
    main()
