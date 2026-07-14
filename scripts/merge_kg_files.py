#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Merge multiple knowledge-graph JSON files.

Combines all JSON files under an input directory into a single merged file.
"""

import json
import sys
from pathlib import Path
from collections import Counter

_KIT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_KIT_ROOT))

from kg_normalizer import normalize_node_type, normalize_relation_type

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

def merge_kg_files(input_dir: str, output_file: str, exclude_patterns: list = None):
    """
    Merge knowledge-graph JSON files.

    Args:
        input_dir: Input directory containing per-document JSON files
        output_file: Output file path
        exclude_patterns: Filename patterns to exclude (e.g. ['merged_kg_all.json'])
    """
    print("="*80)
    print("Merge knowledge-graph JSON files")
    print("="*80)

    input_path = Path(input_dir)
    if not input_path.exists():
        print(f"ERROR: directory not found: {input_dir}")
        return False

    # Default excludes: already-merged outputs (including dated variants)
    default_excludes = [
        'merged_kg_all.json',
        'merged_kg_all_normalized.json',
        'merged_kg_all_normalized_cleaned.json',
        'merged_kg.json'
    ]
    # Skip any file whose name starts with merged_kg
    exclude_patterns = exclude_patterns or default_excludes

    # Collect per-PDF JSON files; skip merged outputs
    json_files = []
    for file in input_path.glob('*.json'):
        if file.name.startswith('merged_kg'):
            continue
        if file.name in exclude_patterns:
            continue
        json_files.append(file)

    if not json_files:
        print(f"ERROR: no JSON files found in {input_dir}")
        return False

    print(f"\nFound {len(json_files)} JSON file(s)")

    all_entities = []
    all_relations = []
    all_sources = set()
    entity_name_map = {}  # (name, type) -> entity (dedup)
    relation_set = set()  # (head, tail, relation) (dedup)

    print("\nReading and merging files...")
    for i, json_file in enumerate(json_files, 1):
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            entities = data.get('entities', [])
            relations = data.get('relations', [])
            sources = data.get('sources', [])

            if sources:
                all_sources.update(sources)
            else:
                # Fall back to filename stem when sources is missing
                all_sources.add(json_file.stem)

            for entity in entities:
                name = entity.get('name', '').strip()
                entity_type = normalize_node_type(entity.get('type', ''))
                entity['type'] = entity_type

                if not name:
                    continue

                key = (name, entity_type)
                if key not in entity_name_map:
                    entity_name_map[key] = entity
                    all_entities.append(entity)
                else:
                    existing = entity_name_map[key]
                    existing_aliases = set(existing.get('aliases', []))
                    new_aliases = set(entity.get('aliases', []))
                    existing['aliases'] = list(existing_aliases | new_aliases)

            for relation in relations:
                head = relation.get('head', '').strip()
                tail = relation.get('tail', '').strip()
                rel_type = normalize_relation_type(relation.get('relation', ''))
                relation['relation'] = rel_type
                relation['head_type'] = normalize_node_type(relation.get('head_type', ''))
                relation['tail_type'] = normalize_node_type(relation.get('tail_type', ''))

                if not head or not tail:
                    continue

                key = (head, tail, rel_type)
                if key not in relation_set:
                    relation_set.add(key)
                    all_relations.append(relation)

            if i % 10 == 0:
                print(f"  Processed {i}/{len(json_files)} file(s)...")

        except Exception as e:
            print(f"  WARNING: failed to process {json_file.name}: {e}")
            continue

    print("Merge complete")
    print(f"  Entities: {len(all_entities):,}")
    print(f"  Relations: {len(all_relations):,}")
    print(f"  Sources: {len(all_sources):,}")

    entity_types = Counter()
    for entity in all_entities:
        entity_types[entity.get('type', 'unknown')] += 1

    relation_types = Counter()
    for relation in all_relations:
        relation_types[relation.get('relation', 'unknown')] += 1

    print("\nWriting merged output...")
    merged_data = {
        'sources': sorted(list(all_sources)),
        'entities': all_entities,
        'relations': all_relations,
        'statistics': {
            'total_entities': len(all_entities),
            'total_relations': len(all_relations),
            'total_sources': len(all_sources),
            'entity_types': dict(entity_types),
            'relation_types': dict(relation_types),
        }
    }

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(merged_data, f, ensure_ascii=False, indent=2)

    print(f"Saved: {output_file}")

    print("\n" + "="*80)
    print("Merge statistics")
    print("="*80)
    print("Entity types:")
    for etype, count in sorted(entity_types.items(), key=lambda x: -x[1]):
        percentage = (count / len(all_entities) * 100) if all_entities else 0
        print(f"  {etype:15s}: {count:6,} ({percentage:5.1f}%)")

    print("\nRelation types:")
    for rtype, count in sorted(relation_types.items(), key=lambda x: -x[1]):
        percentage = (count / len(all_relations) * 100) if all_relations else 0
        print(f"  {rtype:15s}: {count:6,} ({percentage:5.1f}%)")

    return True

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Merge knowledge-graph JSON files')
    parser.add_argument('-i', '--input',
                       default='data/input',
                       help='Input directory (default: data/input)')
    parser.add_argument('-o', '--output',
                       default='data/output/latest/merged_kg.json',
                       help='Output file path (default: data/output/latest/merged_kg.json)')
    parser.add_argument('-e', '--exclude', nargs='+',
                       help='Filename patterns to exclude')

    args = parser.parse_args()

    success = merge_kg_files(
        input_dir=args.input,
        output_file=args.output,
        exclude_patterns=args.exclude
    )

    sys.exit(0 if success else 1)
