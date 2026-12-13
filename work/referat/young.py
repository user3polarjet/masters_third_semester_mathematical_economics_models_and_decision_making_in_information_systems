"""Задача 3: теорема Янга. Конкретний приклад за схемою лекції 20 -> build/young.json + рисунок."""
import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx

OUT = pathlib.Path(__file__).resolve().parent / "build"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "serif", "font.size": 10, "svg.fonttype": "none"})

C = "ABC"
U = [(1, "ABC"), (1, "BCA"), (1, "CAB")]  # профіль u: цикл Кондорсе, n1 = 3 виборці


def pref(prof):
    return {x: {y: sum(c for c, p in prof if p.index(x) < p.index(y)) for y in C if y != x} for x in C}


def condorcet(prof):
    pr = pref(prof)
    w = [x for x in C if all(pr[x][y] > pr[y][x] for y in C if y != x)]
    return w[0] if w else None


def build(a):
    """a — переможець правила на u. b — той, хто б'є a у u з m голосами (m > n1/2)."""
    n1 = sum(c for c, _ in U)
    pr = pref(U)
    b = next(y for y in C if y != a and pr[y][a] > pr[a][y])
    m = pr[b][a]
    third = next(x for x in C if x not in (a, b))
    W = [(2 * m, a + b + third), (n1, b + a + third)]  # 2m виборців a>b>.., n1 виборців b>a>..
    uu = [(2 * c, p) for c, p in U]  # u двічі
    total = uu + W
    return dict(a=a, b=b, m=m, n1=n1, W=W, uu=uu, total=total,
                cw_u=condorcet(U), cw_uu=condorcet(uu), cw_W=condorcet(W), cw_total=condorcet(total),
                pref_u=pref(U), pref_W=pref(W), pref_total=pref(total), N_W=sum(c for c, _ in W),
                N_total=sum(c for c, _ in total))


cases = {a: build(a) for a in C}
for a, c in cases.items():
    assert c["cw_u"] is None and c["cw_W"] == a and c["cw_total"] == c["b"] != a, a
(OUT / "young.json").write_text(json.dumps(dict(candidates=C, u=U, cases=cases), ensure_ascii=False, indent=2))

# ---------- рисунок для випадку a = A: три орграфи ----------
cs = cases["A"]
pos = {"A": (0, 1), "B": (-1, -0.7), "C": (1, -0.7)}
fig, axs = plt.subplots(1, 3, figsize=(8, 3.4))
for ax, (title, pr, cw) in zip(axs, [
    ("u: 3 виборці", cs["pref_u"], None),
    (f"W: {cs['N_W']} виборців", cs["pref_W"], cs["cw_W"]),
    (f"(u, u, W): {cs['N_total']} виборців", cs["pref_total"], cs["cw_total"])]):
    G = nx.DiGraph(); G.add_nodes_from(C)
    lab = {}
    for x in C:
        for y in C:
            if x != y and pr[x][y] > pr[y][x]:
                G.add_edge(x, y); lab[(x, y)] = f"{pr[x][y]}:{pr[y][x]}"
    nx.draw_networkx_nodes(G, pos, ax=ax, node_size=700, edgecolors="k",
                           node_color=["#f5b7b1" if x == cw else "#dde6f3" for x in C])
    nx.draw_networkx_labels(G, pos, ax=ax)
    nx.draw_networkx_edges(G, pos, ax=ax, arrowsize=18, node_size=700, connectionstyle="arc3,rad=0.0")
    nx.draw_networkx_edge_labels(G, pos, lab, ax=ax, font_size=10, label_pos=0.5, rotate=False)
    ax.set_title(title + ("\nнемає переможця Кондорсе" if cw is None else f"\nпереможець Кондорсе: {cw}"), fontsize=10)
    ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.2, 1.4); ax.axis("off")
fig.tight_layout(); fig.savefig(OUT / "fig8_young.svg"); plt.close(fig)
for a, c in cases.items():
    print(a, "b =", c["b"], "m =", c["m"], "CW(W) =", c["cw_W"], "CW(total) =", c["cw_total"], c["N_total"])
