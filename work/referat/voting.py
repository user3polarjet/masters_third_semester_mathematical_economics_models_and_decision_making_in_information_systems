"""Задача 2: правила голосування. Профіль -> build/voting.json + рисунки."""
import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

OUT = pathlib.Path(__file__).resolve().parent / "build"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "serif", "font.size": 10, "svg.fonttype": "none"})

C = ["A", "B", "C", "D"]
# (кількість виборців, повний порядок від найкращого до найгіршого)
PROFILE = [(6, "BCDA"), (12, "CBDA"), (3, "DACB"), (12, "ADBC"), (2, "ADCB")]
W_BORDA = [3, 2, 1, 0]   # ваги Борда «одиниця»: m-1, ..., 0
W_CUSTOM = [5, 2, 1, 0]  # довільні ваги
N = sum(c for c, _ in PROFILE)
m = len(C)

plur = {x: sum(c for c, p in PROFILE if p[0] == x) for x in C}


def positional(w):
    return {x: sum(c * w[p.index(x)] for c, p in PROFILE) for x in C}


borda, wborda = positional(W_BORDA), positional(W_CUSTOM)
# pref[x][y] = скільки виборців вважають x кращим за y
pref = {x: {y: sum(c for c, p in PROFILE if p.index(x) < p.index(y)) for y in C if y != x} for x in C}
copeland = {x: sum((pref[x][y] > pref[y][x]) - (pref[x][y] < pref[y][x]) for y in C if y != x) for x in C}
simpson = {x: min(pref[x].values()) for x in C}


def winners(score):
    mx = max(score.values())
    return [x for x in C if score[x] == mx]


rules = {"plurality": plur, "borda": borda, "borda_custom": wborda, "copeland": copeland, "simpson": simpson}
condorcet = [x for x in C if all(pref[x][y] > pref[y][x] for y in C if y != x)]
data = dict(
    candidates=C, profile=[[c, p] for c, p in PROFILE], N=N, w_borda=W_BORDA, w_custom=W_CUSTOM,
    scores=rules, winners={k: winners(v) for k, v in rules.items()},
    pref=pref, condorcet=condorcet,
)
(OUT / "voting.json").write_text(json.dumps(data, ensure_ascii=False, indent=2))

# ---------- Рис. 6: бали за правилами ----------
titles = {"plurality": "Відносна більшість", "borda": "Борда (3,2,1,0)",
          "borda_custom": "Борда (5,2,1,0)", "copeland": "Копленд", "simpson": "Сімпсон"}
fig, axs = plt.subplots(2, 3, figsize=(7.5, 5.6))
axs.flat[5].axis("off")
for ax, (k, sc) in zip(axs.flat, rules.items()):
    w = winners(sc)
    ax.bar(C, [sc[x] for x in C], color=["#c0392b" if x in w else "#8aa6c8" for x in C])
    for i, x in enumerate(C):
        ax.text(i, sc[x], str(sc[x]), ha="center", va="bottom" if sc[x] >= 0 else "top", fontsize=9)
    ax.axhline(0, c="k", lw=.6)
    ax.set_title(f"{titles[k]}\nпереможець: {', '.join(w)}", fontsize=10)
fig.tight_layout(); fig.savefig(OUT / "fig6_scores.svg"); plt.close(fig)

# ---------- Рис. 7: попарні перемоги ----------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.5, 3.6))
M = np.array([[pref[x][y] - pref[y][x] if x != y else 0 for y in C] for x in C])
v = abs(M).max()
a1.imshow(M, cmap="RdBu_r", vmin=-v, vmax=v)
a1.set_xticks(range(m)); a1.set_yticks(range(m)); a1.set_xticklabels(C); a1.set_yticklabels(C)
for i in range(m):
    for j in range(m):
        if i != j:
            a1.text(j, i, f"{pref[C[i]][C[j]]}:{pref[C[j]][C[i]]}", ha="center", va="center", fontsize=9,
                    color="white" if abs(M[i, j]) > 0.6 * v else "black")
a1.set_title("Голоси «рядок : стовпець»", fontsize=10)
G = nx.DiGraph()
G.add_nodes_from(C)
for x in C:
    for y in C:
        if x != y and pref[x][y] > pref[y][x]:
            G.add_edge(x, y)
pos = {"A": (-1, 1), "B": (1, 1), "C": (1, -1), "D": (-1, -1)}
nx.draw_networkx_nodes(G, pos, ax=a2, node_color=["#f5b7b1" if x in condorcet else "#dde6f3" for x in C],
                       edgecolors="k", node_size=800)
nx.draw_networkx_labels(G, pos, ax=a2)
nx.draw_networkx_edges(G, pos, ax=a2, arrowsize=16, node_size=800, connectionstyle="arc3,rad=0.1")
a2.set_title("Орграф: $x \\to y$, якщо $x$ перемагає $y$", fontsize=10)
a2.set_xlim(-1.5, 1.5); a2.set_ylim(-1.5, 1.5); a2.axis("off")
fig.tight_layout(); fig.savefig(OUT / "fig7_pairwise.svg"); plt.close(fig)

print("N =", N)
for k, sc in rules.items():
    print(f"{k:13}", sc, "->", winners(sc))
print("Condorcet:", condorcet)
