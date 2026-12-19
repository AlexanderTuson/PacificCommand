"""Build the 38 x 38 cultural similarity matrix and cluster it.

Run:  python cultural_similarity/build_similarity.py
Writes to output/cultural_similarity/.
"""
import csv
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import linkage, dendrogram, fcluster, leaves_list
from scipy.spatial.distance import squareform

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cultural_data import P, NEIGHBOURHOODS, MACRO, ROOT_GROUPS

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "output", "cultural_similarity")
os.makedirs(OUT, exist_ok=True)

WEIGHTS = {"heritage": 0.30, "inst": 0.20, "values": 0.20, "material": 0.15, "economy": 0.15}
K_CUT = 8

ids = list(P)
n = len(ids)
label = {i: f"{i} {P[i]['name']}" for i in ids}

# ---------- heritage ----------
nb_of = {c: nb for nb, cs in NEIGHBOURHOODS.items() for c in cs.split()}


def jaccard(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if a | b else 0.0


def root_affinity(r1, r2):
    if r1 == r2:
        return 1.0
    best = 0.0
    for group, v in ROOT_GROUPS:
        if r1 in group and r2 in group:
            best = max(best, v)
    return best


def cultures(p):
    return [p["root"], *p["extras"]]


heritage = np.zeros((n, n))
for a, i in enumerate(ids):
    for b, j in enumerate(ids):
        pi, pj = P[i], P[j]
        nbi = {nb_of[c] for c in cultures(pi)}
        nbj = {nb_of[c] for c in cultures(pj)}
        mi = {MACRO[x] for x in nbi}
        mj = {MACRO[x] for x in nbj}
        heritage[a, b] = (0.40 * root_affinity(pi["root"], pj["root"])
                          + 0.35 * jaccard(nbi, nbj)
                          + 0.25 * jaccard(mi, mj))

# ---------- tag dimensions: IDF-weighted cosine ----------


def tag_sim(key):
    vocab = sorted({t for i in ids for t in P[i][key]})
    idx = {t: k for k, t in enumerate(vocab)}
    X = np.zeros((n, len(vocab)))
    for a, i in enumerate(ids):
        for t in P[i][key]:
            X[a, idx[t]] = 1.0
    df = X.sum(axis=0)
    X = X * np.log((1 + n) / (1 + df) + 1.0)  # smoothed IDF
    norm = np.linalg.norm(X, axis=1, keepdims=True)
    norm[norm == 0] = 1.0
    X = X / norm
    return X @ X.T


dims = {"heritage": heritage, "inst": tag_sim("I"), "values": tag_sim("V"),
        "material": tag_sim("M"), "economy": tag_sim("E")}


def combine(w):
    S = sum(w[k] * dims[k] for k in dims)
    S = np.clip(S, 0, 1)
    np.fill_diagonal(S, 1.0)
    return S


S = combine(WEIGHTS)

# ---------- clustering ----------


def cluster(S, k=None, method="average"):
    D = 1 - S
    np.fill_diagonal(D, 0)
    Z = linkage(squareform(D, checks=False), method=method)
    return Z, (fcluster(Z, k, criterion="maxclust") if k else None)


def silhouette(S, labels):
    D = 1 - S
    sc = []
    for a in range(n):
        same = [b for b in range(n) if labels[b] == labels[a] and b != a]
        if not same:
            sc.append(0.0)
            continue
        ai = D[a, same].mean()
        bi = min(D[a, [b for b in range(n) if labels[b] == c]].mean()
                 for c in set(labels) if c != labels[a])
        sc.append((bi - ai) / max(ai, bi))
    return float(np.mean(sc))


Z, lab = cluster(S, K_CUT)
sil_by_k = {k: silhouette(S, fcluster(Z, k, criterion="maxclust")) for k in range(3, 14)}

# ---------- sensitivity to weights ----------
rng = np.random.default_rng(42)
base = np.array(list(WEIGHTS.values()))
co = np.zeros((n, n))
RUNS = 300
for _ in range(RUNS):
    w = rng.dirichlet(base * 40)
    Sw = combine(dict(zip(WEIGHTS, w)))
    _, lw = cluster(Sw, K_CUT)
    co += (lw[:, None] == lw[None, :])
co /= RUNS

# ---------- outputs ----------


def write_matrix(path, M):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([""] + ids)
        for a, i in enumerate(ids):
            w.writerow([i] + [f"{100 * M[a, b]:.1f}" for b in range(n)])


write_matrix(os.path.join(OUT, "similarity_matrix.csv"), S)
for k, M in dims.items():
    write_matrix(os.path.join(OUT, f"dim_{k}.csv"), M)
write_matrix(os.path.join(OUT, "cluster_stability.csv"), co)

order = leaves_list(Z)
oid = [ids[k] for k in order]

# heatmap
fig, ax = plt.subplots(figsize=(14, 12))
im = ax.imshow(S[np.ix_(order, order)] * 100, cmap="viridis", vmin=0, vmax=100)
ax.set_xticks(range(n)); ax.set_yticks(range(n))
ax.set_xticklabels([label[i] for i in oid], rotation=90, fontsize=7)
ax.set_yticklabels([label[i] for i in oid], fontsize=7)
fig.colorbar(im, ax=ax, shrink=0.7, label="similarity (0-100)")
ax.set_title("Cultural similarity, 38 realms (ordered by clustering)")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "heatmap.png"), dpi=140)
plt.close(fig)

# dendrogram
fig, ax = plt.subplots(figsize=(11, 12))
thr = Z[-(K_CUT - 1), 2] - 1e-9
dendrogram(Z, labels=[label[i] for i in ids], orientation="left", leaf_font_size=8,
           color_threshold=thr, ax=ax)
ax.axvline(thr, color="grey", ls="--", lw=0.8)
ax.set_title(f"Average-linkage dendrogram (dashed line = {K_CUT} clusters)")
ax.set_xlabel("distance (1 - similarity)")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "dendrogram.png"), dpi=140)
plt.close(fig)

# power-level affinity (mean over persona pairs)
powers = list(dict.fromkeys(P[i]["power"] for i in ids))
PA = np.zeros((len(powers), len(powers)))
for a, pa in enumerate(powers):
    for b, pb in enumerate(powers):
        ia = [k for k, i in enumerate(ids) if P[i]["power"] == pa]
        ib = [k for k, i in enumerate(ids) if P[i]["power"] == pb]
        vals = [S[x, y] for x in ia for y in ib if x != y]
        PA[a, b] = np.mean(vals)
fig, ax = plt.subplots(figsize=(9, 8))
im = ax.imshow(PA * 100, cmap="viridis")
ax.set_xticks(range(len(powers))); ax.set_yticks(range(len(powers)))
ax.set_xticklabels(powers, rotation=90); ax.set_yticklabels(powers)
for a in range(len(powers)):
    for b in range(len(powers)):
        ax.text(b, a, f"{PA[a, b] * 100:.0f}", ha="center", va="center", color="w", fontsize=7)
ax.set_title("Mean similarity between the 13 powers' personas")
fig.colorbar(im, ax=ax, shrink=0.7)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "power_affinity.png"), dpi=140)
plt.close(fig)

# report
lines = ["# Cultural similarity: 38 realms", "",
         "Weights: " + ", ".join(f"{k} {int(v * 100)}%" for k, v in WEIGHTS.items()),
         "", "Files: `similarity_matrix.csv`, `dim_*.csv`, `cluster_stability.csv`, "
         "`heatmap.png`, `dendrogram.png`, `power_affinity.png`.", "",
         "## Silhouette by number of clusters (average linkage)", ""]
lines += [f"- k={k}: {v:.3f}" for k, v in sil_by_k.items()]
lines += ["", f"## {K_CUT} clusters", ""]
for c in sorted(set(lab), key=lambda c: min(ids.index(i) for i, l in zip(ids, lab) if l == c)):
    members = [i for i, l in zip(ids, lab) if l == c]
    mi = [ids.index(i) for i in members]
    inner = np.mean([S[x, y] for x in mi for y in mi if x < y]) if len(mi) > 1 else float("nan")
    stab = np.mean([co[x, y] for x in mi for y in mi if x < y]) if len(mi) > 1 else float("nan")
    lines.append(f"### Cluster {c} (mean internal similarity {100 * inner:.0f}, stability {stab:.2f})")
    for i in members:
        lines.append(f"- {label[i]} ({P[i]['power']}; {P[i]['root']} + {', '.join(P[i]['extras'])})")
    lines.append("")

lines += ["## Nearest neighbours and outliers", "",
          "| Realm | Cluster | Top 3 neighbours (score) | Mean sim to all others |", "|---|---|---|---|"]
for a, i in enumerate(ids):
    nn = sorted((b for b in range(n) if b != a), key=lambda b: -S[a, b])[:3]
    txt = "; ".join(f"{ids[b]} ({100 * S[a, b]:.0f})" for b in nn)
    mean_all = (S[a].sum() - 1) / (n - 1)
    lines.append(f"| {label[i]} | {lab[a]} | {txt} | {100 * mean_all:.0f} |")

lines += ["", "## Bridges (nearest out-of-cluster match close to nearest in-cluster match)", ""]
bridges = []
for a, i in enumerate(ids):
    ins = [S[a, b] for b in range(n) if b != a and lab[b] == lab[a]]
    outs = [(S[a, b], b) for b in range(n) if lab[b] != lab[a]]
    if not ins:
        continue
    o, ob = max(outs)
    bridges.append((o - max(ins), i, ids[ob], o, max(ins)))
for gap, i, j, o, ins_ in sorted(bridges, reverse=True)[:8]:
    lines.append(f"- {label[i]} is closer to {label[j]} ({100 * o:.0f}) than to anything in its own cluster ({100 * ins_:.0f})"
                 if gap > 0 else
                 f"- {label[i]}: nearest outside match {label[j]} ({100 * o:.0f}) vs inside ({100 * ins_:.0f})")

lines += ["", "## Power-to-power affinity (mean persona similarity)", "",
          "| | " + " | ".join(p[:7] for p in powers) + " |", "|---|" + "---|" * len(powers)]
for a, pa in enumerate(powers):
    lines.append(f"| {pa} | " + " | ".join(f"{PA[a, b] * 100:.0f}" for b in range(len(powers))) + " |")

with open(os.path.join(OUT, "REPORT.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print("done; silhouette:", {k: round(v, 3) for k, v in sil_by_k.items()})
