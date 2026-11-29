"""Total the minutes of a time-tracking export per client."""
import csv
from collections import Counter


def minutes(duration: str) -> int:
    """'1:30' -> 90. Durations stay whole minutes; a float never reaches a total."""
    hours, mins = duration.split(":")
    return int(hours) * 60 + int(mins)


def total(rows) -> Counter:
    out = Counter()
    for row in rows:
        out[row["client"]] += minutes(row["duration"])
    return out


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))
