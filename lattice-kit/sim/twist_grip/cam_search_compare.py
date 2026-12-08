"""Lotion cam ring: caps served per FEA-evaluated design for the three searches.

  BO      cam_bo_lotion.py    GP + UCB, sets from two diameter cuts
  LLM     cam_llm_lotion.py   propose + critique, same space
  hybrid  cam_lotion_sets.py  GP trained on all BO + LLM FEA screens flexible set layouts (sets may leave out caps
                              no geometry can serve); its x position counts the BO + LLM designs it learned from.

Solid lines: caps served as buildable: every lobe set's pivot holes on one plate pair (holes >= 7.5 mm apart for the
M3 nut pockets) and the 1 mm lead-in chamfer not counted as load-bearing (cam_lotion_sets sets bl.LEAD_IN = 1).
Thin dotted lines: the BO and LLM designs scored the way those runs did (neither rule). Lobe height <= 15 mm.
Writes figures/cam_search_compare.png."""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cam_bo_lotion as bl     # noqa: E402
import cam_llm_lotion as ll    # noqa: E402
import cam_lotion_sets as ls   # noqa: E402


def per_design(rows, groups_col=False):
    by = {}
    for r in rows:
        by.setdefault(int(r["design"]), []).append(r)
    out = []
    for d, rs in sorted(by.items()):
        if any(not r["f"] for r in rs):
            out.append((d, 0, 0))
            continue
        if groups_col:
            ls.install(ls.parse(rs[0]["groups"]))
        else:
            bl.sets_of = ls.ORIG_SETS
            bl._GEO.clear()
        lead, bl.LEAD_IN = bl.LEAD_IN, 0.0
        free = len(bl.fea_score(rs)["served"])
        bl.LEAD_IN = lead
        ps = ls.plate_score(rs)
        out.append((d, free, len(ps[0][1]) if ps and ps[0] else 0))
    return out


def best(v):
    out, m = [], -1
    for n in v:
        m = max(m, n)
        out.append(m)
    return out


bo = per_design(bl.load())
llm = per_design(ll.load())
hy = per_design(ls.load(), groups_col=True)
n_prior = len(bo) + len(llm) - 1                       # baseline shared

fig, ax = plt.subplots(figsize=(8.5, 4.4))
for seq, x0, lab, c, mk in [(bo, 0, "Bayesian optimization", "#e8622c", "o"),
                            (llm, 0, "LLM propose + critique", "#2a6fdb", "s"),
                            (hy, n_prior, "hybrid: GP on all earlier FEA, flexible lobe sets", "#2f9e57", "D")]:
    xs = [x0 + i + 1 for i in range(len(seq))]
    ax.scatter(xs, [p for _, _, p in seq], color=c, s=22, marker=mk, alpha=0.6, zorder=3)
    ax.step(xs, best([p for _, _, p in seq]), where="post", color=c, lw=2, label=lab)
    if x0 == 0:
        ax.step(xs, best([f for _, f, _ in seq]), where="post", color=c, lw=1, ls=":")
ax.plot([], [], color="0.4", lw=1, ls=":", label="as scored in the BO / LLM runs (no plate or lead-in rule)")
ax.axhline(4, color="0.5", ls="--", lw=0.8)
ax.text(1, 3.55, "sizing rules, as first scored: 4", color="0.4", fontsize=8)
ax.axvline(n_prior + 0.5, color="0.75", lw=0.8)
ax.text(n_prior + 0.2, 1.0, f"hybrid starts from the {n_prior} BO + LLM designs", color="0.4", fontsize=8,
        ha="right")
ax.set_xlabel("FEA-evaluated designs")
ax.set_ylabel("caps served with lotion, of 11\n(one plate pair, 1 mm lead-in)")
ax.set_ylim(0, 11.5)
ax.set_xlim(0, n_prior + len(hy) + 2)
ax.set_yticks(range(0, 12))
ax.grid(alpha=0.3)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(loc="upper left", frameon=False, fontsize=9)
fig.tight_layout()
out = os.path.join(bl.ROOT, "figures", "cam_search_compare.png")
fig.savefig(out, dpi=160)
print(out)
for name, seq in (("BO", bo), ("LLM", llm), ("hybrid", hy)):
    print(f"{name}: {len(seq)} designs; best ignoring plate rule {max(f for _, f, _ in seq)}, "
          f"best one plate {max(p for _, _, p in seq)}")
# counts the report and the comparison figures read (data/study/search_compare.json)
import json  # noqa: E402
summary = {name: dict(designs=len(seq), best_as_run=max(f for _, f, _ in seq),
                      best_buildable=max(p for _, _, p in seq))
           for name, seq in (("BO", bo), ("LLM", llm), ("hybrid", hy))}
json.dump(summary, open(os.path.join(bl.ROOT, "data", "study", "search_compare.json"), "w"), indent=1)
print(summary)
