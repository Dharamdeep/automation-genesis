import argparse
import json
from contextlib import closing
from pathlib import Path

from pydantic import TypeAdapter

from app.repository import history

from .miner import Resolution
from .promoter import package

parser = argparse.ArgumentParser()
parser.add_argument("resolutions", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--version", default="1.0.0")
parser.add_argument("--auto-export", action="store_true")
args = parser.parse_args()
with closing(history()) as db:
    print(
        json.dumps(
            package(
                db,
                TypeAdapter(list[Resolution]).validate_json(
                    args.resolutions.read_bytes()
                ),
                args.output,
                args.version,
                auto_export=args.auto_export,
            ),
            indent=2,
        )
    )
