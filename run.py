#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Main pipeline: PDF extract → merge JSON → Neo4j

  python run.py
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from pipeline_common import copy_to_latest, default_merge_input_dir, run_script

EXTRACT = ROOT / "scripts" / "extract_kg_from_pdf.py"
MERGE = ROOT / "scripts" / "merge_kg_files.py"
NEO4J = ROOT / "scripts" / "creat_graph.py"


def main() -> int:
    ap = argparse.ArgumentParser(description="BA-KG: extract / merge / Neo4j")
    ap.add_argument("--run-id", default="")
    ap.add_argument("--extract", action="store_true")
    ap.add_argument("--extract-only", action="store_true")
    ap.add_argument("--count", type=int, default=None)
    ap.add_argument("--input-dir", type=Path, default=None)
    ap.add_argument("--skip-merge", action="store_true")
    ap.add_argument("--neo4j", action="store_true")
    args = ap.parse_args()

    run_id = args.run_id or datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out = ROOT / "data" / "output" / run_id
    merged = out / "merged_kg.json"
    input_dir = (args.input_dir or default_merge_input_dir()).resolve()

    if args.extract or args.extract_only:
        argv = ["--pdf-dir", str(ROOT / "data" / "pdfs"), "--output-dir", str(ROOT / "data" / "raw")]
        if args.count is not None:
            argv += ["--count", str(args.count)]
        if run_script(EXTRACT, argv) != 0:
            return 1
        input_dir = ROOT / "data" / "raw"
        if args.extract_only:
            return 0

    if not args.skip_merge:
        if not input_dir.is_dir():
            print(f"ERROR: directory not found: {input_dir}", file=sys.stderr)
            return 1
        out.mkdir(parents=True, exist_ok=True)
        if run_script(MERGE, ["-i", str(input_dir), "-o", str(merged)]) != 0:
            return 1
        copy_to_latest(out, ["merged_kg.json"])

    if args.neo4j:
        if not merged.is_file():
            print(f"ERROR: merged file not found: {merged}", file=sys.stderr)
            return 1
        if run_script(NEO4J, ["--input", str(merged)]) != 0:
            return 1

    print(f"OK  input={input_dir}  merged={merged}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
