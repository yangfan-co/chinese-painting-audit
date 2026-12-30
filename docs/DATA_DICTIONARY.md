# Data dictionary

All CSVs are UTF-8 and use a header row. Prompt IDs follow `Pxxxxx`; image filenames encode the prompt ID and seed, with generator suffixes for SDXL and PixArt.

## Core data

| File | Rows | Key columns | Description |
|---|---:|---|---|
| `data/prompts_full.csv` | 1,875 | `prompt_id`, `prompt_text`, factor columns | Full crossed prompt design: 5 genres x 5 subjects x 3 whitespace x 5 compositions x 5 spatial relations. The main corpus observes 300 cells. |
| `data/prompts_en.csv` | 300 | `prompt_id`, `prompt_en`, `clip_tokens` | English translations used for SDXL and PixArt generation and for English-only CLIP scoring. |
| `data/minimal_pairs_1950.csv` | 1,950 | `pair_type`, `prompt_a_id`, `prompt_b_id` | Single-factor prompt pairs in the 300-cell grid: subject 600, genre 600, relation 450, whitespace 300. |
| `data/scores_corpus.csv` | 8,100 | `generator`, `file`, `prompt_id`, `seed`, `metric`, `value` | MUSIQ, LIQE, and CLIP cosine scores: 2,700 images x 3 metrics. |
| `data/scores_laion_aes.csv` | 2,700 | `generator`, `file`, `prompt_id`, `seed`, `value` | Archived Project AES scores, one per image. |
| `data/qc_joined.csv` | 2,700 | `file`, `generator`, `prompt_id`, `seed`, prompt factors, `ws_ratio`, `white_ratio`, `latency_s` | Image-level QC and prompt metadata. |
| `data/image_features.csv` | 2,700 | `file`, generator/prompt/seed keys, four frozen scores, `edge_density`, `luminance_sd`, `ws_ratio` | Combined score and image-feature table used by the balance audit. |
| `data/rescored.csv` | 2,700 | `file`, `generator`, `prompt_id`, `seed`, `en`, `project_head`, `linear_head` | Fixed-image rescoring controls for English-only cosine and the activation-removed AES head. |
| `data/image_hashes.csv` | 2,700 | `file`, `source_dir`, `sha256`, `size_bytes` | SHA-256 manifest for all generated PNGs; image files themselves are not included. |

## Derived sensitivity and drift tables

- `data/factor_sensitivity_4factors_by_seed.csv` — per-seed and three-seed factor effects, including Cohen's effect size, t statistic, p-value, and direction rate.
- `data/factor_sensitivity_expanded.csv` — signed and absolute response summaries with intervals.
- `data/factor_sensitivity_matrix.csv` and `data/factor_sensitivity_full.csv` — factor-pair response summaries.
- `data/domain_drift.csv` — pairwise score-distribution comparisons (mean difference, Cohen's d, KS statistic).
- `data/TABLE1_4factors.csv` — compact four-factor summary table.

## Audit outputs

- `audit/protocol_summary.csv` — one row per archived metric-generator comparison (12 rows), with `baseline_gap`, `radius_k{k}`, `epsilon_star_k{k}`, `worst_gap_eps050_k{k}`, and `reversible_eps050_k{k}` for `k=1,2,3`.
- `audit/stability_coverage.csv` — stable/reversible counts and coverage for each order and relative budget.
- `audit/protocol_hashes.json` — input hashes and summary counts.
- `audit/responses/` — response and sensitivity outputs. `pixels.csv.gz`, `orders.csv.gz`, and `common_orders.csv.gz` are compressed for repository size.
- `audit/supplementary_checks/` — held-out-seed transfer, human-baseline contrasts, and run summary.
- `audit/responses/` small tables include `seeds.csv`, `whitespace.csv`, `pooled.csv`, `endpoint_rules.csv`, `generator_specific.csv`, `report.json`, `robustness.csv`, `crosscheck.csv`, `common_ranges.csv`, and `generator_ranges.csv`.

## Evaluation exports

- `evaluation/tasks/mllm_whitespace_tasks.csv` — 300 judge tasks (100 source contrasts x 3 generators).
- `evaluation/tasks/human_calibration_tasks.csv` — 90 matched image pairs shared with the human panel.
- `evaluation/tasks/mllm_judge_prompt.md` — fixed judge prompt.
- `evaluation/human/responses.csv` — anonymized A-E responses, 1,485 rows including repeats.
- `evaluation/human/repeats.csv` — 135 repeated-task records.
- `evaluation/human/image_check.csv` — 180 panel images with SHA-256 and edge density.
- `evaluation/human/` — criterion-level reliability, agreement, discordant-pair, and audit-summary tables.
- `evaluation/mllm/mllm_full_results_v1.jsonl.gz` — 1,184 archived MLLM calls; 1,170 successful and JSON-valid completions.
- `evaluation/mllm/` — derived MLLM agreement, choice-distribution, order-reversal, provider-audit, and run-setting files.
