# Prompt-Distribution Ranking Stability Audit

This audit is the paper's named evaluation protocol. It treats a benchmark report as a ranking together with the prompt-distribution conditions under which that ranking remains unchanged.

## Inputs

The protocol uses the archived finite prompt grid, the score-gap table, the shared-weight results, and the held-out-seed table. It does not introduce new generated images or substitute values from the earlier manuscript version.

- Archived comparisons: **12** metric--generator comparisons, using MUSIQ, LIQE, CLIP cosine, and Project AES.
- Reweighting hierarchy: order `k=1` preserves one-way factor margins, `k=2` adds all two-way factor tables, and `k=3` adds three-way products.
- Relative cell budgets: 0.25, 0.50, 1.00.
- Threshold calculation: `epsilon_star = baseline_gap / residual_radius`.
- A lead is stable at a given `(epsilon, k)` when `baseline_gap - epsilon * residual_radius > 0`.

## Outputs

- `protocol_summary.csv` gives each comparison's baseline lead, residual radius, critical budget, and worst-case gap at 50% budget for each margin order.
- `stability_coverage.csv` gives the number and fraction of archived leads that remain positive at each budget and margin order.
- `protocol_hashes.json` records the source-file hashes and the summary counts used in the manuscript.

At `k=1` and a 50% cell budget, the current archived data contain **5 reversible leads and 7 stable leads**. The shared-weight program finds **5** individually reversible comparisons and a jointly reversible subset of size **4** at the same budget. These are finite-grid audit outputs, not a synthetic benchmark expansion.
