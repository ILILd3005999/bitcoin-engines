"""Expériences du moteur 2. Usage : python -m experiments.run_mining {grid|stability|policy|all}

Écrit dans results/ : CSV/JSON avec paramètres, réglages numériques, version du code, temps de calcul.
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from selfish.mdp import ACTIONS, FORKS
from selfish.solver import solve

OUT = Path(__file__).resolve().parent.parent / "results"
OUT.mkdir(exist_ok=True)
EPS, TOL, LMAX = 1e-6, 1e-10, 40
ALPHAS_REQUIRED = [0.10, 0.20, 0.30, 0.40]
ALPHAS_CURVE = [0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40]
GAMMAS = [0.0, 0.5, 1.0]


def code_version() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"],
                                       cwd=OUT.parent, stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        return "non-versionne"


def row(res):
    return {"alpha": res.alpha, "gamma": res.gamma, "lmax": res.lmax, "eps": res.eps, "tol_vi": TOL,
            "rho_hat": res.rho_hat, "rho_lo": res.rho_lo, "rho_hi": res.rho_hi, "rho_ub_untruncated": res.rho_ub,
            "honest": res.alpha, "gain_vs_honest": res.gain_vs_honest,
            "n_states": res.n_states, "n_bisections": res.n_bisections,
            "n_vi_iterations": res.n_vi_iterations, "seconds": round(res.seconds, 3),
            "complete": res.complete, "code_version": code_version(), "method": "A-Sapirshtein"}


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def grid():
    rows = []
    for g in GAMMAS:
        for a in ALPHAS_CURVE:
            res = solve(a, g, LMAX, EPS, TOL)
            rows.append(row(res))
            print(f"alpha={a:.2f} gamma={g:.1f} rho={res.rho_hat:.6f} ({res.seconds:.1f}s)", flush=True)
    write_csv(OUT / "mining_grid.csv", rows)
    write_csv(OUT / "mining_12_cases.csv", [r for r in rows if round(r["alpha"], 2) in ALPHAS_REQUIRED])
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    for g, c in zip(GAMMAS, ["tab:blue", "tab:orange", "tab:green"]):
        pts = [r for r in rows if r["gamma"] == g]
        ax.plot([r["alpha"] for r in pts], [r["rho_hat"] for r in pts], "o-", color=c, label=f"optimal, γ = {g}")
    xs = np.linspace(0.1, 0.4, 2)
    ax.plot(xs, xs, "k--", label="minage honnête (ρ = α)")
    ax.set_xlabel("α (part de puissance de l'attaquant)")
    ax.set_ylabel("revenu relatif ρ̂")
    ax.set_title(f"Revenu relatif optimal (Lmax = {LMAX})")
    ax.legend(); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(OUT / "mining_rho_vs_alpha.png", dpi=160); plt.close(fig)


def stability():
    rows = []
    for (a, g), lmaxs in {(0.30, 0.5): [10, 20, 40], (0.40, 0.0): [10, 20, 40, 80]}.items():
        for L in lmaxs:
            res = solve(a, g, L, EPS, TOL)
            rows.append(row(res))
            print(f"alpha={a} gamma={g} lmax={L} rho={res.rho_hat:.7f} ({res.seconds:.1f}s)", flush=True)
    write_csv(OUT / "mining_stability_lmax.csv", rows)


def policy():
    colors = {"adopt": "#d9d9d9", "override": "#e6550d", "match": "#3182bd", "wait": "#a1d99b"}
    for (a, g) in [(0.35, 0.0), (0.35, 0.5), (0.40, 0.0)]:
        res = solve(a, g, 20, EPS, TOL)
        pol = res.policy
        tag = f"a{int(a*100):02d}_g{int(g*100):03d}"
        with open(OUT / f"policy_{tag}.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(["a", "h", "fork", "action"])
            for (s, act) in sorted(pol.items()):
                w.writerow([s[0], s[1], FORKS[s[2]], act])
        with open(OUT / f"policy_{tag}.json", "w") as f:
            json.dump({"params": row(res), "policy": [{"a": s[0], "h": s[1], "fork": FORKS[s[2]], "action": act}
                                                      for s, act in sorted(pol.items())]}, f, indent=1)
        fig, axes = plt.subplots(1, 3, figsize=(11, 4), sharey=True)
        for fk, ax in enumerate(axes):
            for (s, act) in pol.items():
                if s[2] == fk:
                    ax.add_patch(plt.Rectangle((s[1] - .5, s[0] - .5), 1, 1, color=colors[act]))
            ax.set_xlim(-.5, 12.5); ax.set_ylim(-.5, 12.5); ax.set_aspect("equal")
            ax.set_xticks(range(0, 13, 2)); ax.set_yticks(range(0, 13, 2))
            ax.set_title(f"fork = {FORKS[fk]}"); ax.set_xlabel("h (blocs honnêtes)")
        axes[0].set_ylabel("a (blocs privés)")
        handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in colors.values()]
        fig.legend(handles, list(colors), loc="lower center", ncol=4, bbox_to_anchor=(0.5, 0.0))
        fig.suptitle(f"Politique optimale, α = {a}, γ = {g}, Lmax = 20 (zone a, h ≤ 12)")
        fig.tight_layout(rect=(0, 0.1, 1, 0.95)); fig.savefig(OUT / f"policy_map_{tag}.png", dpi=160)
        plt.close(fig)
        print("politique exportée", tag, flush=True)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    for name, fn in [("grid", grid), ("stability", stability), ("policy", policy)]:
        if what in (name, "all"):
            fn()
