# Scripts

- `validate_repository.py` — checks row counts, required columns, and package checksums.
- `balance_audit.py` — solves the finite-grid reweighting box programs and shared-weight programs from the packaged tables.
- `build_ranking_stability_protocol.py` — builds the protocol summary, coverage table, hashes, and protocol text.
- `selection_audit.py` — evaluates all 64 two-way margin subsets and writes the minimal-table selection outputs.

Run these after installing `requirements.txt`. Outputs from the first and third scripts are written to `derived/`; the second writes to `audit/`.

The packaged `derived/` directory contains precomputed outputs; `weights.csv.gz` and `joint_weights.csv.gz` are compressed to keep the repository small.
