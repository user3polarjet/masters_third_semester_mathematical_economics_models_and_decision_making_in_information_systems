"""Теоретична частина: Терстоун, Сааті, Павлов на спільному прикладі + експерименти -> build/theory.json, рисунки."""
import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import linprog
from scipy.stats import norm

OUT = pathlib.Path(__file__).resolve().parent / "build"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "serif", "font.size": 11, "svg.fonttype": "none"})
RI = {3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32}
NAMES = ["A", "B", "C", "D"]


# ---------------------------------------------------------------- Сааті
def eig_weights(G):
    w, v = np.linalg.eig(G)
    k = np.argmax(w.real)
    x = np.abs(v[:, k].real)
    return x / x.sum(), float(w[k].real)


def gm_weights(G):
    x = np.prod(G, axis=1) ** (1 / len(G))
    return x / x.sum()


def consistency(G):
    n = len(G)
    lam = eig_weights(G)[1]
    ci = (lam - n) / (n - 1)
    return lam, ci, ci / RI[n]


# ---------------------------------------------------------------- Павлов (ЛП 2.4 / 2.5)
def pavlov(G, mask=None, mode=1):
    """mode 0: r=1 (модель 2.4); mode 1: r=1/(g-1)^(2/3) (модель 2.5). mask[i,j]=False — елемент відсутній."""
    n = len(G)
    mask = np.ones((n, n), bool) if mask is None else mask
    pairs = [(i, j) for i in range(n) for j in range(n) if i != j and mask[i, j] and G[i, j] >= 1]
    P = len(pairs)
    c = np.zeros(n + P)
    A = []
    for k, (i, j) in enumerate(pairs):
        g = G[i, j]
        c[n + k] = 1.0 if (mode == 0 or g == 1) else 1 / (g - 1) ** (2 / 3)
        for s in (1, -1):
            row = np.zeros(n + P)
            row[i], row[j], row[n + k] = s, -s * g, -1
            A.append(row)
    res = linprog(c, A_ub=np.array(A), b_ub=np.zeros(len(A)), A_eq=[np.r_[np.ones(n), np.zeros(P)]],
                  b_eq=[1], bounds=[(0, None)] * (n + P), method="highs")
    return res.x[:n]


# ---------------------------------------------------------------- Терстоун (модифікований)
def thurstone(X):
    """X[i, l] — оцінка альтернативи i експертом l. Повертає (S/N, M)."""
    m, n = X.shape
    N = n * n
    p = np.zeros((m, m))
    for i in range(m):
        for j in range(m):
            if i != j:
                p[i, j] = (X[i][:, None] - X[j][None, :] >= 0).sum() / N
    pc = np.clip(p, 1 / (2 * N), 1 - 1 / (2 * N))  # щоб probit був скінченним
    # змінні: M_1..M_m, y; D = 1 => різниця = sqrt(2) * probit(p)
    pairs = [(i, j) for i in range(m) for j in range(m) if i < j]
    A, b = [], []
    for i, j in pairs:
        d = np.sqrt(2) * norm.ppf(pc[i, j])
        for s in (1, -1):
            row = np.zeros(m + 1)
            row[i], row[j], row[m] = s, -s, -1
            A.append(row); b.append(s * d)
        if p[i, j] > 0.5:  # M_i >= M_j
            row = np.zeros(m + 1); row[j], row[i] = 1, -1; A.append(row); b.append(0)
        elif p[i, j] < 0.5:
            row = np.zeros(m + 1); row[i], row[j] = 1, -1; A.append(row); b.append(0)
    c = np.zeros(m + 1); c[m] = 1
    res = linprog(c, A_ub=np.array(A), b_ub=b, A_eq=[np.r_[np.ones(m), 0]], b_eq=[0],
                  bounds=[(None, None)] * m + [(0, None)], method="highs")
    return p, res.x[:m], res.x[m]


out = {}
rng = np.random.default_rng(2026)

# ===== 1. Терстоун: один приклад =====
M_true = np.array([7.0, 6.0, 5.0, 4.0])
SIG = 1.5
X = np.round(np.clip(M_true[:, None] + SIG * rng.normal(size=(4, 5)), 0, 10))  # 4 проєкти, 5 експертів, шкала 0..10
p, M_hat, y = thurstone(X)
out["thurstone_example"] = dict(X=X.tolist(), p=p.tolist(), M=M_hat.tolist(), y=float(y), M_true=M_true.tolist())

# ===== 2. Терстоун: точність від кількості експертів =====
def thurstone_accuracy(sigmas, ns, trials=300):
    res = {"thurstone": [], "mean": []}
    for n in ns:
        a = b = 0
        for _ in range(trials):
            Xs = M_true[:, None] + np.array(sigmas)[:, None] * rng.normal(size=(4, n))
            _, M, _ = thurstone(Xs)
            a += int(np.argmax(M) == 0)
            b += int(np.argmax(Xs.mean(axis=1)) == 0)
        res["thurstone"].append(a / trials); res["mean"].append(b / trials)
    return res

NS = [2, 3, 5, 10, 20, 40]
acc_eq = thurstone_accuracy([1.5] * 4, NS)
acc_neq = thurstone_accuracy([0.5, 1.0, 2.0, 3.0], NS)
out["thurstone_acc"] = dict(ns=NS, equal=acc_eq, unequal=acc_neq)

# ===== 3. Спільний приклад Сааті/Павлов =====
w_true = np.array([0.45, 0.30, 0.15, 0.10])
G0 = np.array([[w_true[i] / w_true[j] for j in range(4)] for i in range(4)])  # ідеальна матриця
G = G0.copy()
G[0, 3], G[3, 0] = 9.0, 1 / 9.0  # експерт помилився в парі A-D: має бути 4.5
G_missing_mask = np.ones((4, 4), bool); G_missing_mask[0, 3] = G_missing_mask[3, 0] = False
G_incomplete = G0.copy()


def row(Gm, mask=None):
    r = {}
    if mask is None:
        we, lam = eig_weights(Gm)
        r["eig"] = we.tolist(); r["gm"] = gm_weights(Gm).tolist()
        r["lam"], r["CI"], r["CR"] = consistency(Gm)
    r["lp1"] = pavlov(Gm, mask, 0).tolist(); r["lp2"] = pavlov(Gm, mask, 1).tolist()
    return r

out["example"] = dict(
    w_true=w_true.tolist(), G_ideal=G0.tolist(), G_bad=G.tolist(),
    ideal=row(G0), bad=row(G), incomplete=row(G_incomplete, G_missing_mask))

# ===== 4. Монте-Карло: Сааті проти Павлова =====
def make(w, sig, n_out, rng):
    n = len(w); Gm = np.ones((n, n)); prs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    bad = set(rng.choice(len(prs), n_out, replace=False)) if n_out else set()
    for k, (i, j) in enumerate(prs):
        t = w[i] / w[j] * np.exp(sig * rng.normal())
        if k in bad:
            t *= 3.0 ** rng.choice([-1, 1])
        Gm[i, j], Gm[j, i] = t, 1 / t
    return Gm

def mc(n=5, sig=0.1, n_out=0, trials=300):
    r = {m: [] for m in ("eig", "gm", "lp1", "lp2")}; top = {m: 0 for m in r}; bad_cr = 0
    for _ in range(trials):
        w = rng.uniform(0.3, 1, n) ** 2; w /= w.sum(); Gm = make(w, sig, n_out, rng)
        bad_cr += consistency(Gm)[2] > 0.1
        for m, x in (("eig", eig_weights(Gm)[0]), ("gm", gm_weights(Gm)), ("lp1", pavlov(Gm, None, 0)), ("lp2", pavlov(Gm, None, 1))):
            r[m].append(np.abs(x - w).sum()); top[m] += int(np.argmax(x) == np.argmax(w))
    return dict(err={m: float(np.mean(v)) for m, v in r.items()}, top={m: top[m] / trials for m in top}, cr_bad=bad_cr / trials)

mcres = {f"{o}_{s}": mc(5, s, o) for o in (0, 1, 2, 3) for s in (0.1, 0.3)}
out["mc"] = mcres

def mc_missing(n=5, sig=0.1, trials=200):
    res = {}
    for k in (0, 1, 2, 3, 4):
        errs = []
        for _ in range(trials):
            w = rng.uniform(0.3, 1, n) ** 2; w /= w.sum(); Gm = make(w, sig, 0, rng)
            prs = [(i, j) for i in range(n) for j in range(i + 1, n)]
            while True:  # випадково прибираємо k пар, граф лишається зв'язним
                drop = rng.choice(len(prs), k, replace=False) if k else []
                mask = np.ones((n, n), bool)
                for d in drop:
                    i, j = prs[d]; mask[i, j] = mask[j, i] = False
                deg = (mask & ~np.eye(n, dtype=bool)).sum(axis=1)
                if (deg > 0).all():
                    break
            errs.append(np.abs(pavlov(Gm, mask, 1) - w).sum())
        res[k] = float(np.mean(errs))
    return res

out["missing"] = mc_missing()
(OUT / "theory.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))

# ================= Рисунки =================
# --- Рис. 9: Терстоун ---
fig, axs = plt.subplots(1, 2, figsize=(7.5, 3.6))
ax = axs[0]
t = np.linspace(-4, 4, 200)
for i, nm in enumerate(NAMES):
    ax.plot(t * 1.5 + M_true[i], norm.pdf(t) / 1.5, label=f"{nm}, $M={M_true[i]:.0f}$")
ax.set_xlabel("оцінка за шкалою 0–10"); ax.set_ylabel("густина"); ax.legend(fontsize=8)
ax.set_title("Модель: оцінки проєктів", fontsize=10)
ax = axs[1]
ax.plot(NS, acc_eq["thurstone"], "o-", label="Терстоун, однакова дисперсія")
ax.plot(NS, acc_eq["mean"], "s--", label="середня оцінка, однакова дисперсія")
ax.plot(NS, acc_neq["thurstone"], "o-", label="Терстоун, різні дисперсії")
ax.plot(NS, acc_neq["mean"], "s--", label="середня оцінка, різні дисперсії")
ax.set_xscale("log"); ax.minorticks_off(); ax.set_xticks(NS); ax.set_xticklabels(NS)
ax.set_xlabel("кількість експертів $n$"); ax.set_ylabel("частка знайдених кращих")
ax.set_title("Знайдено кращий проєкт", fontsize=10)
ax.grid(alpha=.3); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(OUT / "fig9_thurstone.svg"); plt.close(fig)

# --- Рис. 10: Сааті проти Павлова ---
fig, axs = plt.subplots(2, 2, figsize=(7.5, 6.8))
ex = out["example"]
ax = axs[0, 0]
idx = np.arange(4); wd = 0.16
for k, (lab, vals) in enumerate([("істинні ваги", w_true), ("Сааті (власний вектор)", ex["bad"]["eig"]),
                                 ("Сааті (середнє геометричне)", ex["bad"]["gm"]), ("Павлов (ЛП 2.5)", ex["bad"]["lp2"]),
                                 ("Павлов, пару A–D прибрано", ex["incomplete"]["lp2"])]):
    ax.bar(idx + (k - 2) * wd, vals, wd, label=lab)
ax.set_xticks(idx); ax.set_xticklabels(NAMES); ax.set_ylabel("вага")
ax.set_title("Одна помилка експерта ($\\gamma_{AD}=9$ замість 4.5)", fontsize=10); ax.legend(fontsize=7)
ax = axs[0, 1]
labs = ["0", "1", "2", "3"]; xs = np.arange(4)
for k, (m, nm) in enumerate([("eig", "Сааті, власний вектор"), ("gm", "Сааті, сер. геом."), ("lp2", "Павлов (2.5)")]):
    ax.bar(xs + (k - 1) * 0.26, [mcres[f"{o}_0.1"]["err"][m] for o in range(4)], 0.26, label=nm)
ax.set_xticks(xs); ax.set_xticklabels(labs); ax.set_xlabel("грубих помилок серед 10 пар")
ax.set_ylabel("середня похибка ваг"); ax.legend(fontsize=8)
ax.set_title("Малий шум ($\\sigma=0.1$) + грубі помилки", fontsize=10)
ax = axs[1, 0]
ks = sorted(out["missing"])
ax.plot(ks, [out["missing"][k] for k in ks], "o-", c="#2e6fa7")
ax.axhline(mcres["0_0.1"]["err"]["gm"], c="gray", ls=":", label="Сааті на повній матриці")
ax.set_xlabel("відсутніх пар із 10")
ax.set_ylabel("похибка ваг"); ax.set_title("Павлов на неповній матриці", fontsize=10); ax.legend(fontsize=8)
ax.set_xticks(ks); ax.grid(alpha=.3)
ax = axs[1, 1]
for k, (m, nm) in enumerate([("gm", "Сааті, сер. геом."), ("lp1", "Павлов (2.4)"), ("lp2", "Павлов (2.5)")]):
    ax.bar(xs + (k - 1) * 0.26, [mcres[f"{o}_0.1"]["top"][m] for o in range(4)], 0.26, label=nm)
ax.set_xticks(xs); ax.set_xticklabels(labs); ax.set_xlabel("грубих помилок серед 10 пар")
ax.set_ylabel("частка знайдених кращих"); ax.set_ylim(0, 1.15); ax.legend(fontsize=7, ncol=3, loc="upper center")
ax.set_title("Знайдено кращий проєкт ($\\sigma=0.1$)", fontsize=10)
fig.tight_layout(); fig.savefig(OUT / "fig10_saaty_pavlov.svg"); plt.close(fig)

print("Терстоун приклад: p=\n", np.round(p, 2), "\nM=", np.round(M_hat, 2), "y=", round(y, 3))
print("acc eq", acc_eq); print("acc neq", acc_neq)
print("example bad:", {k: np.round(v, 3) for k, v in ex["bad"].items()})
print("example incomplete:", {k: np.round(v, 3) for k, v in ex["incomplete"].items()})
print("missing:", out["missing"])
print("cr_bad(1 outlier, 0.1) =", mcres["1_0.1"]["cr_bad"], " (0 outliers):", mcres["0_0.1"]["cr_bad"])
