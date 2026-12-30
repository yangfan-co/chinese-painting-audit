#!/usr/bin/env python3
"""Validate row counts, schema expectations, and checksums of the packaged audit data."""
from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = [
    'README.md',
    'CITATION.cff',
    'DATA_LICENSE.md',
    'LICENSE',
    'assets/protocol_overview.png',
    'assets/fig_experimental_design.png',
    'assets/fig_balance_sensitivity.png',
    'assets/fig_field_responses.png',
    'assets/fig_composition_effects.png',
]

EXPECTED_ROWS = {
    'data/prompts_full.csv': 1875,
    'data/prompts_en.csv': 300,
    'data/minimal_pairs_1950.csv': 1950,
    'data/scores_corpus.csv': 8100,
    'data/scores_laion_aes.csv': 2700,
    'data/qc_joined.csv': 2700,
    'data/image_features.csv': 2700,
    'data/rescored.csv': 2700,
    'data/image_hashes.csv': 2700,
    'audit/protocol_summary.csv': 12,
    'audit/stability_coverage.csv': 9,
    'evaluation/tasks/mllm_whitespace_tasks.csv': 300,
    'evaluation/tasks/human_calibration_tasks.csv': 90,
    'evaluation/human/responses.csv': 1485,
    'evaluation/human/repeats.csv': 135,
    'evaluation/human/image_check.csv': 180,
}

REQUIRED_COLUMNS = {
    'data/prompts_full.csv': ['prompt_id', 'prompt_text', 'genre', 'subject', 'whitespace', 'relation', 'composition'],
    'data/scores_corpus.csv': ['generator', 'file', 'prompt_id', 'seed', 'metric', 'value'],
    'data/scores_laion_aes.csv': ['generator', 'file', 'prompt_id', 'seed', 'value'],
    'data/image_features.csv': ['file', 'generator', 'prompt_id', 'seed', 'musiq', 'liqe', 'clipscore', 'laion_aes', 'ws_ratio', 'edge_density'],
    'data/rescored.csv': ['file', 'generator', 'prompt_id', 'seed', 'en', 'linear_head'],
    'audit/protocol_summary.csv': ['metric', 'leader', 'other', 'baseline_gap', 'epsilon_star_k1', 'reversible_eps050_k1'],
    'evaluation/human/responses.csv': ['task_id', 'generator', 'criterion', 'rater', 'repeat', 'selected'],
}


def fail(message: str) -> None:
    raise SystemExit(f'VALIDATION FAILED: {message}')


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


for rel in REQUIRED_FILES:
    if not (ROOT / rel).exists():
        fail(f'missing required file {rel}')

for rel, expected in EXPECTED_ROWS.items():
    path = ROOT / rel
    if not path.exists():
        fail(f'missing {rel}')
    df = pd.read_csv(path)
    if len(df) != expected:
        fail(f'{rel}: expected {expected} rows, found {len(df)}')
    for col in REQUIRED_COLUMNS.get(rel, []):
        if col not in df.columns:
            fail(f'{rel}: missing column {col}')

pairs = pd.read_csv(ROOT / 'data/minimal_pairs_1950.csv')
counts = pairs['pair_type'].value_counts().to_dict()
if counts != {'subject': 600, 'genre': 600, 'relation': 450, 'whitespace': 300}:
    fail(f'unexpected pair counts: {counts}')

protocol = pd.read_csv(ROOT / 'audit/protocol_summary.csv')
if len(protocol) != 12 or int((protocol['reversible_eps050_k1'] == True).sum()) != 5:
    fail('protocol summary does not reproduce 12 comparisons / 5 reversible leads')

mllm_path = ROOT / 'evaluation/mllm/mllm_full_results_v1.jsonl.gz'
rows = 0
valid = 0
with gzip.open(mllm_path, 'rt', encoding='utf-8') as f:
    for line in f:
        if not line.strip():
            continue
        obj = json.loads(line)
        rows += 1
        if str(obj.get('json_valid')).lower() == 'true' and str(obj.get('request_succeeded')).lower() == 'true':
            valid += 1
if rows != 1184 or valid != 1170:
    fail(f'MLLM archive: rows={rows}, valid={valid}')

checksums = ROOT / 'checksums.sha256'
if checksums.exists():
    for line in checksums.read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        expected, rel = line.split(None, 1)
        path = ROOT / rel.strip()
        if not path.exists():
            fail(f'checksummed file missing: {rel}')
        actual = sha256(path)
        if actual != expected:
            fail(f'checksum mismatch: {rel}')

print('Repository validation passed.')
print(f'Prompts: 300 observed; full design: 1875; prompt pairs: 1950.')
print(f'Images hashed: {EXPECTED_ROWS["data/image_hashes.csv"]}; MLLM rows: {rows} ({valid} valid).')
print('Protocol: 12 comparisons; 5 reversible leads at k=1, epsilon=0.50.')
