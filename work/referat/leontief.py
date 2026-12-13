"""Задача 1: відкрита модель Леонтьєва. Обчислення -> data.json + SVG-рисунки."""
import json
import pathlib
from fractions import Fraction as F

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

OUT = pathlib.Path(__file__).resolve().parent / "build"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "serif", "font.size": 10, "svg.fonttype": "none"})

# Цілі матриці (×10): A = M/10, щоб обернену рахувати точно (Fraction).
EXAMPLES = {
    "ok": ("Продуктивна, нерозкладна", [[2, 3, 1], [4, 1, 3], [1, 4, 2]]),
    "big": ("λ* > 1", [[6, 7, 3], [5, 5, 6], [4, 6, 5]]),
    "one": ("λ* = 1", [[5, 3, 2], [2, 5, 3], [3, 2, 5]]),
    "red": ("Розкладна, продуктивна", [[2, 3, 0], [1, 2, 0], [3, 2, 4]]),
}
N = 3


def exact_inverse(M):
    """Gauss–Jordan над Fraction. None, якщо матриця вироджена."""
    n = len(M)
    a = [[F(x) for x in row] + [F(int(i == j)) for j in range(n)] for i, row in enumerate(M)]
    for c in range(n):
        p = next((r for r in range(c, n) if a[r][c] != 0), None)
        if p is None:
            return None
        a[c], a[p] = a[p], a[c]
        a[c] = [x / a[c][c] for x in a[c]]
        for r in range(n):
            if r != c and a[r][c] != 0:
                f = a[r][c]
                a[r] = [x - f * y for x, y in zip(a[r], a[c])]
    return [row[n:] for row in a]


def is_irreducible(A):
    G = nx.from_numpy_array((A > 0).astype(int), create_using=nx.DiGraph)
    return nx.is_strongly_connected(G)


def analyse(key):
    title, M10 = EXAMPLES[key]
    A = np.array(M10) / 10
    E_A10 = [[(10 if i == j else 0) - M10[i][j] for j in range(N)] for i in range(N)]  # 10(E-A)
    inv10 = exact_inverse(E_A10)  # (10(E-A))^-1 ; (E-A)^-1 = 10 * inv10
    inv = None if inv10 is None else [[10 * x for x in row] for row in inv10]
    eig = np.linalg.eigvals(A)
    lam = float(max(abs(eig)))
    row_sums = A.sum(axis=1)
    if inv is None:
        verdict = "singular"
    elif all(x > 0 for r in inv for x in r):
        verdict = "positive"
    elif all(x >= 0 for r in inv for x in r):
        verdict = "nonneg"
    else:
        verdict = "has_negative"
    return dict(
        key=key, title=title, A=A.tolist(), A10=M10,
        lam=lam, eig=[[float(z.real), float(z.imag)] for z in eig],
        det_EA=float(np.linalg.det(np.eye(N) - A)),
        row_sums=row_sums.tolist(),
        irreducible=bool(is_irreducible(A)),
        inv=None if inv is None else [[float(x) for x in r] for r in inv],
        inv_exact=None if inv is None else [[str(x) for x in r] for r in inv],
        verdict=verdict,
    )


data = {k: analyse(k) for k in EXAMPLES}
(OUT / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=2))

# ---------- Рис. 1: граф міжгалузевих зв'язків ----------
fig, axs = plt.subplots(2, 2, figsize=(7.5, 6.6))
pos = {0: (0, 1), 1: (-0.9, -0.5), 2: (0.9, -0.5)}
for ax, k in zip(axs.flat, EXAMPLES):
    d = data[k]
    A = np.array(d["A"])
    G = nx.DiGraph()
    G.add_nodes_from(range(N))
    for i in range(N):
        for j in range(N):
            if A[i, j] > 0 and i != j:
                G.add_edge(j, i, w=A[i, j])  # j -> i: i-та галузь споживає j-й продукт
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color="#dde6f3", edgecolors="k", node_size=650)
    nx.draw_networkx_labels(G, pos, {i: str(i + 1) for i in range(N)}, ax=ax)
    nx.draw_networkx_edges(G, pos, ax=ax, arrows=True, arrowsize=14, node_size=650,
                           connectionstyle="arc3,rad=0.18",
                           width=[1 + 4 * G[u][v]["w"] for u, v in G.edges])
    ax.set_title(d["title"] + "\n" + ("граф сильно зв'язний" if d["irreducible"] else "граф не сильно зв'язний"), fontsize=10)
    ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1, 1.5); ax.axis("off")
fig.tight_layout()
fig.savefig(OUT / "fig1_graph.svg"); plt.close(fig)

# ---------- Рис. 2: теплові карти A та (E-A)^-1 ----------
fig, axs = plt.subplots(4, 2, figsize=(6.8, 9.6))
for c, k in enumerate(EXAMPLES):
    d = data[k]
    for r, (name, M) in enumerate([("A", d["A"]), ("(E−A)⁻¹", d["inv"])]):
        ax = axs[c, r]
        if M is None:
            ax.text(0.5, 0.5, "(E−A)⁻¹\nне існує\ndet = 0", ha="center", va="center", fontsize=12)
            ax.axis("off")
            continue
        M = np.array(M)
        v = max(abs(M).max(), 1e-9)
        cmap = plt.get_cmap("RdBu_r" if r else "Blues")
        norm = plt.Normalize(-v if r else 0, v)
        ax.imshow(M, cmap=cmap, norm=norm)
        for i in range(N):
            for j in range(N):
                rgb = cmap(norm(M[i, j]))[:3]
                lum = 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]
                ax.text(j, i, f"{M[i, j]:.2f}", ha="center", va="center", fontsize=9,
                        color="white" if lum < 0.5 else "black")
        ax.set_xticks(range(N)); ax.set_yticks(range(N))
        ax.set_xticklabels(range(1, N + 1)); ax.set_yticklabels(range(1, N + 1))
        ax.set_title(f'{d["title"]}\n{name}' if r == 0 else name, fontsize=9)
fig.tight_layout()
fig.savefig(OUT / "fig2_heatmaps.svg"); plt.close(fig)

# ---------- Рис. 3: ряд Неймана  S_k = E + A + ... + A^k ----------
fig, ax = plt.subplots(figsize=(7.5, 4.2))
for k, st in zip(EXAMPLES, ["-", "--", ":", "-."]):
    A = np.array(data[k]["A"])
    S, P, vals = np.eye(N), np.eye(N), []
    for _ in range(40):
        P = P @ A
        S = S + P
        vals.append(S.sum())
    ax.semilogy(range(1, 41), vals, st, label=f'{data[k]["title"]} (λ*={data[k]["lam"]:.2f})')
ax.set_xlabel("k"); ax.set_ylabel("сума елементів $E+A+\\dots+A^k$")
ax.grid(alpha=.3); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(OUT / "fig3_neumann.svg"); plt.close(fig)

# ---------- Рис. 4: спектр і одиничне коло ----------
fig, axs = plt.subplots(2, 2, figsize=(7, 7))
t = np.linspace(0, 2 * np.pi, 300)
for ax, k in zip(axs.flat, EXAMPLES):
    d = data[k]
    ax.plot(np.cos(t), np.sin(t), "k", lw=.8)
    ax.axhline(0, c="gray", lw=.4); ax.axvline(0, c="gray", lw=.4)
    for re, im in d["eig"]:
        ax.plot(re, im, "o", c="#c0392b" if d["lam"] >= 1 - 1e-9 else "#2e6fa7")
    ax.set_aspect("equal"); ax.set_xlim(-1.8, 1.8); ax.set_ylim(-1.8, 1.8)
    ax.set_title(f'{d["title"]}\nλ*={d["lam"]:.3f}', fontsize=10)
fig.tight_layout(); fig.savefig(OUT / "fig4_spectrum.svg"); plt.close(fig)

# ---------- Рис. 5: конус досяжних c для 2×2 ----------
cases = [("Продуктивна, λ*<1", np.array([[.3, .4], [.2, .5]])),
         ("Непродуктивна, λ*>1", np.array([[.6, .7], [.5, .6]]))]
cone = {}
fig, axs = plt.subplots(1, 2, figsize=(7.5, 3.9))
for ax, (name, A) in zip(axs, cases):
    B = np.eye(2) - A
    lam = max(abs(np.linalg.eigvals(A)))
    inv = np.linalg.inv(B)
    cone[name] = dict(A=A.tolist(), lam=float(lam), inv=inv.tolist(), covers=bool((inv >= 0).all()))
    L = 3
    ax.fill([0, L, L, 0], [0, 0, L, L], color="#f0b27a", alpha=.35, label="$c\\geq 0$ (потрібно)")
    # x >= 0  ->  c = B x : конус, натягнутий на стовпці B
    u, v = B[:, 0], B[:, 1]
    ang = lambda w: np.arctan2(w[1], w[0])
    a1, a2 = sorted([ang(u), ang(v)])
    if a2 - a1 > np.pi:
        a1, a2 = a2, a1 + 2 * np.pi
    th = np.linspace(a1, a2, 60)
    ax.fill(np.r_[0, 6 * np.cos(th)], np.r_[0, 6 * np.sin(th)], color="#5b9bd5", alpha=.35,
            label="$\\{(E-A)x:\\ x\\geq 0\\}$ (досяжно)")
    for w, nm in [(u, "$(E-A)_1$"), (v, "$(E-A)_2$")]:
        ax.annotate("", xy=w * 2.5 / np.linalg.norm(w), xytext=(0, 0), arrowprops=dict(arrowstyle="->", lw=1.5))
        ax.text(*(w * 2.7 / np.linalg.norm(w)), nm, fontsize=9)
    ax.set_xlim(-L, L); ax.set_ylim(-L, L); ax.set_aspect("equal"); ax.grid(alpha=.3)
    ax.axhline(0, c="k", lw=.6); ax.axvline(0, c="k", lw=.6)
    ax.set_title(f"{name}, λ*={lam:.2f}", fontsize=10); ax.legend(fontsize=8, loc="lower left")
fig.tight_layout(); fig.savefig(OUT / "fig5_cone.svg"); plt.close(fig)
data["cone"] = cone

# ---------- Рис. 6: баланс галузей для конкретного попиту c ----------
c_demo = np.array([100.0, 50.0, 80.0])
demo = {}
fig, axs = plt.subplots(1, 2, figsize=(7.5, 3.6))
for ax, k in zip(axs, ["ok", "big"]):
    A = np.array(data[k]["A"]); x = np.linalg.inv(np.eye(N) - A) @ c_demo; Ax = A @ x
    demo[k] = dict(c=c_demo.tolist(), x=x.tolist(), Ax=Ax.tolist())
    idx = np.arange(N)
    ok = (x >= 0).all()
    if ok:
        ax.bar(idx - 0.2, x, 0.38, color="#5b9bd5", label="випуск $x$")
        ax.bar(idx + 0.2, Ax, 0.38, color="#f0b27a", label="з'їдає економіка $Ax$")
        ax.bar(idx + 0.2, c_demo, 0.38, bottom=Ax, color="#82b366", label="споживачам $c$")
        ax.set_ylim(0, x.max() * 1.35)
    else:
        ax.bar(idx, x, 0.5, color="#c0392b", label="потрібний випуск $x$")
        ax.set_ylim(x.min() * 1.3, 40)
    for i in idx:
        ax.text(i - (0.2 if ok else 0), x[i], f"{x[i]:.0f}", ha="center", va="bottom" if x[i] >= 0 else "top", fontsize=9)
    ax.axhline(0, c="k", lw=.6)
    ax.set_xticks(idx); ax.set_xticklabels(["галузь 1", "галузь 2", "галузь 3"])
    ax.set_title(f'{data[k]["title"]}\n' + ("план $x \\geq 0$ існує" if ok else "випуск від'ємний: плану не існує"), fontsize=10)
    ax.legend(fontsize=8, loc="upper left" if ok else "lower right")
fig.tight_layout(); fig.savefig(OUT / "fig6_balance.svg"); plt.close(fig)
data["demo"] = demo
(OUT / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=2))

for k, d in data.items():
    if k not in ("cone", "demo"):
        print(f'{k:4} λ*={d["lam"]:.4f} det={d["det_EA"]:+.4f} irr={d["irreducible"]!s:5} → {d["verdict"]}')
print({k: v["covers"] for k, v in cone.items()})
