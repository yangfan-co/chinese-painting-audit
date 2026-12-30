# Reproducing the core audit

## Environment

Use Python 3.10 or newer and install the packages in `requirements.txt`:

```bash
pip install -r requirements.txt
```

The scripts use `numpy`, `pandas`, `scipy`, and `matplotlib`. No API key or live model call is required for the repository checks or the finite-grid audit.

## Verification

```bash
python scripts/validate_repository.py
```

This checks the expected row counts, schemas, prompt-pair counts, protocol outputs, and SHA-256 checksums of the packaged data and audit files.

## Finite-grid balance audit

```bash
python scripts/balance_audit.py
python scripts/build_ranking_stability_protocol.py
python scripts/selection_audit.py
```

1. `balance_audit.py` reads `data/image_features.csv` and `data/rescored.csv`, constructs the crossed prompt design, and solves the box-constrained linear programs for orders `k=0,1,2,3`. It writes `derived/balance.csv`, `derived/weights.csv`, `derived/held_seeds.csv`, `derived/joint.csv`, `derived/anova.csv`, and `derived/joint_weights.csv`.
2. `build_ranking_stability_protocol.py` reads the balance audit outputs and writes the 12-row protocol summary, stability coverage, input hashes, and protocol description under `audit/`.
3. `selection_audit.py` enumerates the 64 two-way-table subsets for each scoring protocol and writes the subset selection tables and summary figure under `derived/`.

The repository includes precomputed files in `derived/`. The large `weights.csv` and `joint_weights.csv` are stored as `.gz`; running `balance_audit.py` creates the uncompressed versions used by the selection script.

## Evaluation tables

The human and MLLM subtables are included as anonymized derived exports. The human interface was blind to prompt text, requested whitespace level, and generator identity. The archived MLLM prompt was prompt-visible and included the paired source prompts and generator identifier. `evaluation/mllm/mllm_full_results_v1.jsonl.gz` can be read directly with `pandas.read_json(..., lines=True, compression='gzip')` or decompressed with `gzip -d`.

## Notes on provenance

The scripts use the packaged score tables, not external model calls. The original image files are not included; `data/image_hashes.csv` supports checking regenerated images against the evaluated corpus. Human consent/recruitment records and personal identifiers are intentionally excluded.
