#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Import merged KG JSON into Neo4j (standalone kit)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_KIT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_KIT_ROOT))

from py2neo import Node

from kg_normalizer import normalize_node_type, normalize_relation_type

try:
    from config import graph
except ImportError as exc:
    raise SystemExit(
        "Missing config.py — create config.py in the project root and set Neo4j credentials."
    ) from exc


def _safe_str(x: object) -> str:
    return "" if x is None else str(x).strip()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--input",
        type=Path,
        default=_KIT_ROOT / "data" / "output" / "latest" / "merged_kg.json",
        help="merged KG JSON path",
    )
    args = ap.parse_args()

    if graph is None:
        raise SystemExit("Cannot connect to Neo4j — check config.py")
    if not args.input.is_file():
        raise SystemExit(f"File not found: {args.input}")

    print(f"Reading: {args.input}")
    with args.input.open("r", encoding="utf-8") as f:
        data = json.load(f)

    entities = data.get("entities", []) or []
    relations = data.get("relations", []) or []
    print(f"Entities: {len(entities)}")
    print(f"Relations: {len(relations)}")
    print("\nImporting...\n")

    print("1. Entities...")
    entity_count = 0
    for entity in entities:
        try:
            name = _safe_str(entity.get("name"))
            raw_type = _safe_str(entity.get("type")) or "biological_context"
            if not name:
                continue
            et = normalize_node_type(raw_type)
            graph.merge(Node(et, name=name), et, "name")
            entity_count += 1
            if entity_count % 1000 == 0:
                print(f"  {entity_count} entities...")
        except Exception as e:  # noqa: BLE001
            print(f"  entity error: {e}")
    print(f"Done entities: {entity_count}\n")

    print("2. Relations...")
    relation_count = 0
    for relation in relations:
        try:
            head = _safe_str(relation.get("head"))
            tail = _safe_str(relation.get("tail"))
            if not head or not tail:
                continue
            ht = normalize_node_type(_safe_str(relation.get("head_type")) or "biological_context")
            tt = normalize_node_type(_safe_str(relation.get("tail_type")) or "biological_context")
            rt = normalize_relation_type(_safe_str(relation.get("relation")) or "associated_with")

            graph.run(
                f"""
                MERGE (h:{ht} {{name:$head}})
                MERGE (t:{tt} {{name:$tail}})
                MERGE (h)-[r:{rt}]->(t)
                """,
                head=head,
                tail=tail,
            )
            relation_count += 1
            if relation_count % 1000 == 0:
                print(f"  {relation_count} relations...")
        except Exception as e:  # noqa: BLE001
            print(f"  relation error: {e}")
    print(f"Done relations: {relation_count}\n")

    print("3. Stats:")
    try:
        node_count = graph.run("MATCH (n) RETURN count(n) AS c").data()[0]["c"]
        rel_count = graph.run("MATCH ()-[r]->() RETURN count(r) AS c").data()[0]["c"]
        print(f"  nodes: {node_count}")
        print(f"  rels:  {rel_count}")
    except Exception as e:  # noqa: BLE001
        print(f"  stats failed: {e}")

    print("\nImport complete.")


if __name__ == "__main__":
    main()
