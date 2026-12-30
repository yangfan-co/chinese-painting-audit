<p align="center">
  <img src="assets/protocol_overview.png" alt="Prompt-Distribution Ranking Stability Audit overview" width="100%">
</p>

<p align="center">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="Code license: Apache 2.0" src="https://img.shields.io/badge/code%20license-Apache--2.0-5B6B7A">
  <img alt="Data license: CC BY 4.0" src="https://img.shields.io/badge/data%20license-CC%20BY%204.0-2E8B57">
  <img alt="Reproducibility validated" src="https://img.shields.io/badge/reproducibility-validated-6FD6C9">
</p>

> **Reproducibility package** for *When Do Balanced Prompts Preserve Model Rankings? A Metric Audit of Generated Chinese-Style Paintings* by Fan Yang, Ziheng Qin, and Min Yuan (University of Jinan).

This repository contains the prompt roster, English translations, per-image and per-seed scores, image hashes, finite-grid audit code and outputs, and anonymized human and multimodal-judge exports used in the manuscript. The central contribution is the **Prompt-Distribution Ranking Stability Audit**: an exact finite-grid procedure that reports not only which model leads, but also the prompt margins, reweighting budget, and scoring inputs that sustain the lead.

## Headline results

| Result | Value in the archived audit | Interpretation |
|---|---:|---|
| Archived metric-generator comparisons | 12 | Four frozen metrics across three generator pairs |
| Reversible leads at `k=1`, `ε=0.50` | 5 / 12 | One-way prompt histograms still leave room for rank changes |
| Reversible leads at `k=2`, `ε=0.50` | 2 / 12 | Protecting all two-way tables raises the threshold |
| Minimal two-way margin certificate | `m* = 5` | Five of six two-way tables reproduce the full two-way decision |
| Held-out-seed transfer | 30 / 31 preserved with two-way balance | Compared with 26 / 31 under one-way balance, among initially concordant folds |
| Scoring-input audit | 300 Chinese prompts → 25 tokenizer sequences | Fixed-image English rescoring changes Qwen–SDXL KS distance from 0.982 to 0.111 |
| Blind human panel | 5 raters, 90 matched pairs | Visible-whitespace α = 0.516; high-condition choice share = 0.870 |

## Study design

<p align="center">
  <img src="assets/fig_experimental_design.png" alt="Experimental design from prompt grid to score comparisons" width="100%">
</p>

The main corpus observes 300 prompts from a crossed `5 × 5 × 3 × 4` design: five genres, five subjects, three requested whitespace levels, and four directional spatial relations. Qwen-Image-2.1 uses Chinese prompts; SDXL 1.0 and PixArt-Σ use English translations. Three seeds (11, 23, 37) yield 2,700 images. Four frozen scores (MUSIQ, LIQE, CLIP cosine, Project AES) connect the prompt grid to ranking-stability questions.

## What the audit finds

<p align="center">
  <img src="assets/fig_balance_sensitivity.png" alt="Balance sensitivity and scoring protocol summary" width="100%">
  <br><sub><b>Figure 5.</b> Balance sensitivity across protected margins and scoring protocols, including the 64-subset two-way-table search.</sub>
</p>

- One-way prompt balance is not enough to stabilize mean-score rankings: 5 of 12 archived comparisons can reverse at a 50% cell budget.
- Protecting all two-way tables cuts individual reversals to 2 and certifies 10 of 12 leads; five of the six two-way tables are sufficient to reproduce the full two-way decision.
- The exact radius `R_k`, critical budget `ε*_k`, and worst-case lead `L⁻_k` make the gap between a large score difference and a stable score difference explicit.

<p align="center">
  <img src="assets/fig_field_responses.png" alt="Single-field responses and paired score changes" width="100%">
  <br><sub><b>Figure 7.</b> Mean score profiles, field sensitivity M<sub>f</sub>, and paired score-change distributions across the four frozen metrics.</sub>
</p>

## From prompts to image features

The audit is one layer of a broader measurement pathway: prompt edits change generated images, image features summarize visual changes, and frozen metrics convert the resulting image and text inputs into scores.

<p align="center">
  <img src="assets/fig_composition_effects.png" alt="Composition prompts produce distinct image-feature shifts" width="86%">
  <br><sub><b>Figure 9.</b> Standardized paired image-feature effects for four English composition prompts relative to three-distance composition; bars show 95% cluster-bootstrap intervals.</sub>
</p>

- Adaptive whitespace, Sobel edge density, and luminance standard deviation describe selected image-level changes.
- The human panel used a blind image-only interface; prompt text, requested whitespace level, and generator identity were withheld.
- The archived MLLM run was prompt-visible and included the paired source prompts and generator identifier, making it a complementary rather than interchangeable evaluation.

## Repository map

| Directory | Contents |
|---|---|
| `data/` | Prompt roster, English translations, 1,950 minimal prompt pairs, per-image scores, image features, rescoring controls, and the SHA-256 image manifest |
| `audit/` | Protocol summary, stability coverage, derived response tables, panel audit files, and held-out-seed checks |
| `evaluation/` | MLLM task manifests, fixed judge prompt, anonymized A–E human-panel exports, and compressed MLLM raw results |
| `derived/` | Precomputed balance, joint-weight, held-out-seed, and 64-subset margin-selection outputs |
| `scripts/` | Runnable finite-grid audit, protocol builder, margin selection, and repository validation |
| `docs/` | Protocol description, data dictionary, and reproduction guide |
| `assets/` | Figures and protocol overview used in this README |

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python scripts/validate_repository.py
python scripts/balance_audit.py
python scripts/build_ranking_stability_protocol.py
python scripts/selection_audit.py
```

`validate_repository.py` checks sample counts, required columns, protocol totals, and package checksums. The other three scripts recreate the finite-grid audit outputs from the included score tables. All scripts use only the packaged data; no API key or live model call is required.

## Data snapshot

| Asset | Count |
|---|---:|
| Observed prompt cells | 300 |
| Full crossed design | 1,875 |
| Minimal single-factor prompt pairs | 1,950 |
| Generated images hashed | 2,700 (900 per generator) |
| Core metric score rows | 8,100 (MUSIQ, LIQE, CLIP cosine) |
| Project AES score rows | 2,700 |
| Human-panel judgments | 1,485 including 135 repeats |
| MLLM archive rows | 1,184; 1,170 successful and JSON-valid |

## Data availability and privacy

Original generated images are not stored in this repository because of their size. `data/image_hashes.csv` records every image filename, source directory, SHA-256 digest, and byte size, allowing regenerated images to be checked against the evaluated corpus. The human-panel files are anonymized exports labeled A–E; recruitment records, consent records, and personal identifiers are intentionally excluded. `evaluation/mllm/mllm_full_results_v1.jsonl.gz` is gzip-compressed and retains success, validity, retry, and failure fields.

See [`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md) and [`docs/REPRODUCING.md`](docs/REPRODUCING.md) for column-level details and reproduction notes.

## Citation

If you use these materials, please cite the accompanying manuscript and repository. Metadata is provided in [`CITATION.cff`](CITATION.cff).

```bibtex
@misc{yang2026balancedprompts,
  author = {Yang, Fan and Qin, Ziheng and Yuan, Min},
  title = {When Do Balanced Prompts Preserve Model Rankings? A Metric Audit of Generated Chinese-Style Paintings},
  year = {2026},
  howpublished = {Reproducibility repository},
  url = {https://github.com/yangfan-co/chinese-painting-audit}
}
```

## License

- **Code:** Apache License 2.0 — see [`LICENSE`](LICENSE).
- **Data and documentation:** Creative Commons Attribution 4.0 International — see [`DATA_LICENSE.md`](DATA_LICENSE.md).
