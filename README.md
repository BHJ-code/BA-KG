<<<<<<< HEAD
# BA-KG Standalone Pipeline

End-to-end pipeline for bile-acid knowledge graphs: extract entities and relations from PDFs, merge per-paper JSON files, and optionally load the result into Neo4j.

## Project layout

```
├── run.py                 # Main entry: extract → merge → Neo4j
├── pipeline_common.py     # Shared helpers (paths, subprocess runner)
├── kg_normalizer.py       # Standard entity/relation types
├── config.py              # Neo4j connection (edit credentials)
├── requirements.txt
├── scripts/
│   ├── extract_kg_from_pdf.py   # PDF → *_kg.json
│   ├── merge_kg_files.py        # Merge many JSON files → merged_kg.json
│   └── creat_graph.py           # Import merged JSON into Neo4j
└── data/
    ├── pdfs/              # PDF input
    ├── input/             # Pre-built per-paper JSON (used when raw/ is empty)
    ├── raw/               # Extraction output (created by --extract)
    └── output/            # Merged output per run-id
```

## Setup

```bash
pip install -r requirements.txt
```

Create `.env` in the project root:

```env
API_KEY=your_dashscope_key
BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
MODEL_NAME=qwen3-max
```

For Neo4j import, edit `config.py` with your bolt/http URL and credentials.

## Main entry: `run.py`

| Flag | Description |
|------|-------------|
| `--extract` | Run PDF extraction into `data/raw/` before merge |
| `--extract-only` | Extract only; skip merge and Neo4j |
| `--count N` | Process at most N PDFs (passed to the extractor) |
| `--input-dir PATH` | Directory of `*_kg.json` files to merge (default: `data/raw/` if present, else `data/input/`) |
| `--run-id ID` | Output folder name under `data/output/` (default: UTC timestamp) |
| `--skip-merge` | Skip the merge step |
| `--neo4j` | Load `merged_kg.json` into Neo4j after merge |

Default behavior (no flags): merge JSON from the default input directory and write `data/output/<run-id>/merged_kg.json`.

## Typical workflows

**Merge pre-built JSON :**

```bash
python run.py
# → data/output/<run-id>/merged_kg.json
```

**Extract 2 papers, then merge:**

```bash
python run.py --extract --count 2
```

**Full path including Neo4j:**

```bash
python run.py --extract --count 2 --neo4j
```

Scripts under `scripts/` can also be run directly (`extract_kg_from_pdf.py`, `merge_kg_files.py`, `creat_graph.py`); see `--help` on each.

## Output format

Merged JSON structure:

```json
{
  "sources": ["paper_a", "paper_b"],
  "entities": [{ "name": "...", "type": "...", "aliases": [] }],
  "relations": [{ "head": "...", "tail": "...", "relation": "...", "head_type": "...", "tail_type": "..." }],
  "statistics": { "total_entities": 0, "total_relations": 0, ... }
}
```

Standard node types: `chemical`, `disease`, `gene`, `location`, `microbiota`, `pathway`, `protein`, `biological_context`.
=======
# BA-KG
bile acid Knowledge Graph
>>>>>>> 56dd7c6494b6348fce07e1f5c60156e85d43da0f
