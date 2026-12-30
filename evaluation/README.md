# Evaluation exports

This directory contains task manifests and anonymized derived exports for the human and multimodal-judge evaluations.

- `tasks/mllm_whitespace_tasks.csv` — 300 Low-High image-pair tasks (100 source contrasts x 3 generators), seed 11.
- `tasks/human_calibration_tasks.csv` — 90 tasks shared with the human panel (30 source contrasts x 3 generators), seed 11.
- `tasks/mllm_judge_prompt.md` — fixed judge prompt used in the archived MLLM run.
- `human/responses.csv` — 1,485 primary and repeated human responses, anonymized as raters A-E.
- `human/repeats.csv` — 135 repeated-task records for within-rater consistency.
- `human/image_check.csv` — image identity, SHA-256, and edge-density checks for the 180 images in the human panel.
- `human/audit_summary.json` — consolidated human-panel and MLLM audit summary.
- `mllm/mllm_full_results_v1.jsonl.gz` — archived MLLM calls, including retry/failure rows and validity fields. It contains 1,184 rows (1,170 successful valid completions).
- `mllm/` — derived MLLM agreement, choice-distribution, order-reversal, provider-audit, and run-setting files.

The human panel presented only the two images, randomized left-right order, and withheld prompt text, requested whitespace level, and generator identity. The archived MLLM prompt included the paired source prompts and generator identifier, so it is a prompt-visible paired run.
