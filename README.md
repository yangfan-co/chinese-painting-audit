# Chinese Painting Prompt-Balance Audit

Reproducibility package for the manuscript **When Do Balanced Prompts Preserve Model Rankings? A Metric Audit of Generated Chinese-Style Paintings** by Fan Yang, Ziheng Qin, and Min Yuan (University of Jinan).

This repository contains the prompt roster, English translations, per-image and per-seed metric scores, image hashes, finite-grid ranking-stability audit code and outputs, and anonymized human and multimodal-judge evaluation exports described in the paper.

## Study scope

- **Prompts:** 300 prompts from a crossed `5 x 5 x 3 x 4` design over five genres, five subjects, three requested whitespace levels, and four directional spatial relations (left, right, near, far). Composition is fixed at the three-distance level.
- **Generators:** Qwen-Image-2.1 with Chinese prompts; SDXL 1.0 and PixArt-Sigma with English translations.
- **Images:** three seeds (11, 23, 37) per prompt and generator, yielding 2,700 generated images (900 per generator).
- **Frozen scores:** MUSIQ, LIQE, CLIP cosine, and the archived Project AES head. Implementation controls cover English-only CLIP scoring and the activation-removed affine AES head.
- **Human panel:** five independent raters judged 90 matched image pairs under a blind interface (1,350 primary judgments and 135 repeated judgments). The interface withheld prompt text, requested whitespace level, and generator identity.
- **MLLM judgments:** DeepSeek Flash, Qwen3.8-Flash, and GLM-5.3-Flash on 300 Low-High image-pair tasks per judge, with 90 A/B order-reversal repeats.

## Repository layout

- `data/` — prompts, translations, prompt pairs, per-image scores, image features, and image hash manifest.
- `audit/` — protocol outputs, stability coverage, derived response tables, panel summaries, and hold-out checks.
- `evaluation/` — anonymized human-panel exports, MLLM task manifests, and compressed MLLM raw outputs.
- `scripts/` — runnable core audit scripts and repository validation.
- `derived/` — precomputed audit outputs; large weight tables are gzip-compressed.
- `docs/` — protocol description, data dictionary, and reproduction instructions.

## Quick start

```bash
pip install -r requirements.txt
python scripts/validate_repository.py
python scripts/balance_audit.py
python scripts/build_ranking_stability_protocol.py
python scripts/selection_audit.py
```

The first script validates file counts and checksums. The remaining three recompute the finite-grid balance audit, protocol summaries, and the 64-subset two-way margin selection from the included score tables.

## Images

Original 2,700 generated images are not stored in this repository because of their size. `data/image_hashes.csv` records the file name, source directory, SHA-256 digest, and byte size for every image. Images can be regenerated from `data/prompts_full.csv` and `data/prompts_en.csv` with the three generators and seeds documented in `docs/DATA_DICTIONARY.md`, then checked against the hash manifest.

## Human data and privacy

The human files under `evaluation/human/` are anonymized exports labeled A-E. Recruitment records, consent records, and personal identifiers are not included. The MLLM archive contains prompt-visible judge runs; the human panel used a blind image-only interface.

## Licensing

Code is released under the Apache License 2.0 (`LICENSE`). Data and documentation are released under Creative Commons Attribution 4.0 International (`DATA_LICENSE.md`).

## Citation

See `CITATION.cff`.
