import argparse
import json
from datetime import date
from pathlib import Path

from app.engine import registry

from . import analyze, read_csv, review_queue

parser = argparse.ArgumentParser(
    description="Aggregate incident history without changing workflows."
)
parser.add_argument("csv", type=Path)
parser.add_argument("--end", type=date.fromisoformat, required=True)
parser.add_argument("--days", type=int, default=30)
args = parser.parse_args()
try:
    report = analyze(read_csv(args.csv.read_bytes()), registry(), args.end, args.days)
    print(json.dumps(dict(report, queue=review_queue(report)), indent=2))
except ValueError as error:
    parser.error(str(error))
