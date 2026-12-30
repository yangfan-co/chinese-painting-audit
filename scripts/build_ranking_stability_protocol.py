from pathlib import Path
import hashlib, json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
RES = ROOT / 'derived'
AUDIT = ROOT / 'audit'
AUDIT.mkdir(parents=True, exist_ok=True)

BALANCE = RES / 'balance.csv'
JOINT = RES / 'joint.csv'
HELD = RES / 'held_seeds.csv'
INPUTS = [BALANCE, JOINT, HELD]
ARCHIVED_METRICS = ['musiq', 'liqe', 'clipscore', 'laion_aes']
KS = [1, 2, 3]
EPS = [0.25, 0.50, 1.00]

b = pd.read_csv(BALANCE)
arch = b[b['metric'].isin(ARCHIVED_METRICS) & b['order'].isin(KS)].copy()
base = b[b['metric'].isin(ARCHIVED_METRICS) & (b['order'] == 1)].copy()
assert len(base) == 12, len(base)
assert set(base[['metric','leader','other']].apply(tuple, axis=1)) == set((r.metric,r.leader,r.other) for r in base.itertuples())

# The protocol profile is one row per archived metric--generator comparison.
records = []
for r in base.itertuples(index=False):
    row = {
        'metric': r.metric,
        'leader': r.leader,
        'other': r.other,
        'baseline_gap': r.gap,
    }
    for k in KS:
        x = arch[(arch.metric == r.metric) & (arch.leader == r.leader) & (arch.other == r.other) & (arch.order == k)]
        assert len(x) == 1
        x = x.iloc[0]
        row[f'radius_k{k}'] = x.radius
        row[f'epsilon_star_k{k}'] = x.tie_budget
        row[f'worst_gap_eps050_k{k}'] = x.min50
        row[f'reversible_eps050_k{k}'] = bool(x.min50 < -1e-9)
    records.append(row)
summary = pd.DataFrame(records)
summary.to_csv(AUDIT / 'protocol_summary.csv', index=False, float_format='%.12g')

coverage = []
for k in KS:
    x = arch[arch.order == k]
    for eps in EPS:
        survived = int((x.gap - eps * x.radius > 1e-9).sum())
        coverage.append({
            'order_k': k,
            'relative_budget': eps,
            'archived_comparisons': len(x),
            'stable_leads': survived,
            'reversible_leads': len(x) - survived,
            'coverage': survived / len(x),
        })
coverage = pd.DataFrame(coverage)
coverage.to_csv(AUDIT / 'stability_coverage.csv', index=False, float_format='%.12g')

j = pd.read_csv(JOINT)
js = j[(j.protocol == 'original') & (j.order == 1) & (j.slack > 1e-9)].sort_values('size').iloc[0]
h = pd.read_csv(HELD)
h = h[h.metric.isin(ARCHIVED_METRICS) & (h.order == 1)]
h_aligned = h[h.test_gap > 1e-9]
h_flip50 = h_aligned[h_aligned.min50_on_test < -1e-9]

metadata = {
    'protocol': 'Prompt-Distribution Ranking Stability Audit',
    'protocol_short_name': 'PDRS-Audit',
    'source_files': [p.relative_to(ROOT).as_posix() for p in INPUTS],
    'source_sha256': {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in INPUTS},
    'archived_metrics': ARCHIVED_METRICS,
    'archived_comparisons': int(len(base)),
    'orders': KS,
    'budgets': EPS,
    'one_way_budget_050_reversible_leads': int((base.min50 < -1e-9).sum()),
    'one_way_budget_050_stable_leads': int((base.min50 >= -1e-9).sum()),
    'joint_order_1_budget_050_individual_reversals': int(js['individual']),
    'joint_order_1_budget_050_jointly_reversible_subset_size': int(js['size']),
    'joint_order_1_budget_050_slack': float(js['slack']),
    'held_seed_aligned_folds': int(len(h_aligned)),
    'held_seed_aligned_folds_reversed_at_050': int(len(h_flip50)),
}
(AUDIT / 'protocol_hashes.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')

md = f'''# Prompt-Distribution Ranking Stability Audit

This audit is the paper's named evaluation protocol. It treats a benchmark report as a ranking together with the prompt-distribution conditions under which that ranking remains unchanged.

## Inputs

The protocol uses the archived finite prompt grid, the score-gap table, the shared-weight results, and the held-out-seed table. It does not introduce new generated images or substitute values from the earlier manuscript version.

- Archived comparisons: **{len(base)}** metric--generator comparisons, using MUSIQ, LIQE, CLIP cosine, and Project AES.
- Reweighting hierarchy: order `k=1` preserves one-way factor margins, `k=2` adds all two-way factor tables, and `k=3` adds three-way products.
- Relative cell budgets: {', '.join(f'{e:.2f}' for e in EPS)}.
- Threshold calculation: `epsilon_star = baseline_gap / residual_radius`.
- A lead is stable at a given `(epsilon, k)` when `baseline_gap - epsilon * residual_radius > 0`.

## Outputs

- `protocol_summary.csv` gives each comparison's baseline lead, residual radius, critical budget, and worst-case gap at 50% budget for each margin order.
- `stability_coverage.csv` gives the number and fraction of archived leads that remain positive at each budget and margin order.
- `protocol_hashes.json` records the source-file hashes and the summary counts used in the manuscript.

At `k=1` and a 50% cell budget, the current archived data contain **{int((base.min50 < -1e-9).sum())} reversible leads and {int((base.min50 >= -1e-9).sum())} stable leads**. The shared-weight program finds **{int(js['individual'])}** individually reversible comparisons and a jointly reversible subset of size **{int(js['size'])}** at the same budget. These are finite-grid audit outputs, not a synthetic benchmark expansion.
'''
(AUDIT / 'protocol_definition.md').write_text(md, encoding='utf-8')
print('wrote', AUDIT / 'protocol_summary.csv')
print(coverage.to_string(index=False))
print('summary rows', len(summary))
print('metadata', metadata)

