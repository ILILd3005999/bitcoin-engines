"""Résolution du MDP de minage égoïste : revenu relatif optimal par transformation ratio -> récompense linéaire.

Principe (Sapirshtein et al., section 4)
    Pour p dans [0, 1], on remplace la récompense (r_a, r_h) par (1-p) r_a - p r_h.
    Le gain moyen optimal g(p) est strictement décroissant en p et g(p) >= 0  <=>  rho* >= p.
    On trouve donc rho* par dichotomie sur p.

Contrôle d'erreur
    * Pour chaque p, l'itération de valeur relative fournit des bornes certifiées sur g(p) :
          min_s (Tv - v)(s)  <=  g(p)  <=  max_s (Tv - v)(s)       (Puterman, MDP unichaîne)
      Si la borne basse est > 0, alors rho* >= p ; si la borne haute est < 0, alors rho* < p.
    * La dichotomie renvoie donc un intervalle [rho_lo, rho_hi] qui encadre le revenu relatif du
      MDP TRONQUÉ (arithmétique flottante, sans certification d'intervalles).
    * La troncature (lmax) restreint l'ensemble des stratégies : rho(lmax) est une borne INFÉRIEURE
      du revenu relatif du modèle non tronqué, croissante avec lmax. Nous ne calculons pas de borne
      supérieure pour le modèle non tronqué : la convergence en lmax est étudiée expérimentalement.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import breadth_first_order
from scipy.sparse.linalg import spsolve

from .mdp import ACTIONS, ADOPT, MATCH, OVERRIDE, WAIT, SelfishMiningMDP, FORKS

NEG = -np.inf


def bellman(mdp: SelfishMiningMDP, p: float, v: np.ndarray):
    """Opérateur de Bellman (maximisation) pour la récompense (1-p) r_a - p r_h."""
    q = np.full((len(ACTIONS), mdp.n), NEG)
    for k in range(len(ACTIONS)):
        val = (1 - p) * mdp.exp_ra[k] - p * mdp.exp_rh[k] + mdp.P[k] @ v
        q[k] = np.where(mdp.mask[k], val, NEG)
    return q.max(axis=0), q.argmax(axis=0)


def gain_bounds(mdp: SelfishMiningMDP, p: float, tol: float = 1e-10, max_iter: int = 200000,
                v0: np.ndarray | None = None):
    """Itération de valeur relative (avec transformation d'apériodicité, tau = 1/2).

    Retourne (borne_basse, borne_haute, politique, nb_iterations, converge, v). Les bornes restent
    valides quel que soit v0 : un démarrage à chaud ne change pas la certification.
    """
    v = np.zeros(mdp.n) if v0 is None else v0.copy()
    lo = hi = 0.0
    pol = np.zeros(mdp.n, dtype=int)
    for it in range(1, max_iter + 1):
        tv, pol = bellman(mdp, p, v)
        d = tv - v
        lo, hi = float(d.min()), float(d.max())
        if hi - lo < tol:
            return lo, hi, pol, it, True, v
        v = 0.5 * v + 0.5 * tv
        v -= v[0]
    return lo, hi, pol, max_iter, False, v


def evaluate_policy(mdp: SelfishMiningMDP, pol: np.ndarray):
    """Revenu relatif EXACT d'une politique stationnaire : rho = E[R_a] / (E[R_a] + E[R_h]).

    Rapport des récompenses cumulées (pas la moyenne des ratios), via la distribution stationnaire
    de la chaîne induite, restreinte aux états atteignables depuis l'état initial.
    """
    n = mdp.n
    ppi = sp.csr_matrix((n, n))
    ra = np.zeros(n)
    rh = np.zeros(n)
    for k in range(len(ACTIONS)):
        sel = (pol == k)
        ppi = ppi + sp.diags(sel.astype(float)) @ mdp.P[k]
        ra += np.where(sel, mdp.exp_ra[k], 0.0)
        rh += np.where(sel, mdp.exp_rh[k], 0.0)
    reach = breadth_first_order(ppi, 0, directed=True, return_predecessors=False)
    m = len(reach)
    sub = ppi[reach][:, reach].tocsc()
    a_mat = (sub.T - sp.identity(m, format="csc")).tolil()
    a_mat[m - 1, :] = 1.0
    b = np.zeros(m)
    b[m - 1] = 1.0
    pi = spsolve(a_mat.tocsc(), b)
    era, erh = float(pi @ ra[reach]), float(pi @ rh[reach])
    return era / (era + erh), era, erh


@dataclass
class MiningResult:
    alpha: float
    gamma: float
    lmax: int
    eps: float
    rho_hat: float            # revenu relatif exact de la politique extraite
    rho_lo: float             # borne basse certifiée (MDP tronqué)
    rho_hi: float             # borne haute certifiée (MDP tronqué)
    rho_ub: float             # borne haute du modèle NON tronqué (MDP sur-payant, Prop. 3 et Cor. 14)
    n_states: int
    n_bisections: int
    n_vi_iterations: int
    seconds: float
    complete: bool
    policy: dict = field(repr=False, default_factory=dict)

    @property
    def gain_vs_honest(self) -> float:
        return self.rho_hat - self.alpha


def solve(alpha: float, gamma: float, lmax: int, eps: float = 1e-6, tol: float = 1e-10,
          max_iter: int = 200000) -> MiningResult:
    """Revenu relatif optimal et politique associée (option A : dichotomie + MDP tronqués)."""
    t0 = time.perf_counter()
    mdp = SelfishMiningMDP(alpha, gamma, lmax)
    lo_p, hi_p = alpha, 1.0   # rho* >= alpha (minage honnête admissible), rho* <= 1
    total_it, nb, complete, v = 0, 0, True, None
    while hi_p - lo_p > eps:
        mid = 0.5 * (lo_p + hi_p)
        lo, hi, _, it, ok, v = gain_bounds(mdp, mid, tol, max_iter, v)
        total_it += it
        nb += 1
        complete &= ok
        if lo > 0:
            lo_p = mid
        elif hi < 0:
            hi_p = mid
        else:
            # g(mid) = 0 à la tolérance près (mid est quasiment la racine). Le taux de croissance de la
            # chaîne principale est dans [1/2, 1] (article, lemme 11), donc |rho* - mid| <= 2 |g| :
            # on resserre l'encadrement autour de mid au lieu de le laisser large.
            lo_p = max(lo_p, mid + 2.0 * min(lo, 0.0) - 1e-9)
            hi_p = min(hi_p, mid + 2.0 * max(hi, 0.0) + 1e-9)
            break
    p_final = 0.5 * (lo_p + hi_p)
    _, _, pol, it, ok, _ = gain_bounds(mdp, p_final, tol, max_iter, v)
    total_it += it
    complete &= ok
    rho, _, _ = evaluate_policy(mdp, pol)
    policy = {s: ACTIONS[pol[i]] for i, s in enumerate(mdp.states)}
    rho_ub = upper_bound(alpha, gamma, lmax, lo_p, tol, max_iter)
    return MiningResult(alpha, gamma, lmax, eps, rho, lo_p, hi_p, rho_ub, mdp.n, nb, total_it,
                        time.perf_counter() - t0, complete, policy)


def upper_bound(alpha: float, gamma: float, lmax: int, rho_lo: float, tol: float = 1e-10,
                max_iter: int = 200000) -> float:
    """Borne supérieure certifiée du revenu relatif optimal du modèle NON tronqué.

    Article, Cor. 14 : si v*_rho >= 0 alors  rho + 2 u_rho >= max REV, où u_rho est la valeur du MDP
    sur-payant N_rho^T. Ici rho = rho_lo (certifié : borne basse de gain > 0, ou honnête si rho_lo = alpha)
    et u_rho est majorée par la borne haute du gain de l'itération de valeur relative.
    """
    over = SelfishMiningMDP(alpha, gamma, lmax, overpay=True)
    _, hi, _, _, _, _ = gain_bounds(over, rho_lo, tol, max_iter)
    return rho_lo + 2.0 * max(hi, 0.0)


# ---------------------------------------------------------------- politiques de référence
def honest_policy(mdp: SelfishMiningMDP) -> np.ndarray:
    """Minage honnête : publier tout bloc trouvé, adopter la chaîne honnête sinon."""
    pol = np.full(mdp.n, WAIT)
    for i, (a, h, f) in enumerate(mdp.states):
        if h > a:
            pol[i] = ADOPT
        elif a > h:
            pol[i] = OVERRIDE
    return pol


def sm1_policy(mdp: SelfishMiningMDP) -> np.ndarray:
    """Stratégie SM1 (Eyal-Sirer) dans le MDP : adopt si h > a, override si a = h + 1 et h >= 1,
    match si a = h (fork relevant), sinon wait."""
    pol = np.full(mdp.n, WAIT)
    for i, (a, h, f) in enumerate(mdp.states):
        if h > a:
            pol[i] = ADOPT
        elif a == h + 1 and h >= 1:
            pol[i] = OVERRIDE
        elif a == h and f == 1 and h >= 1:
            pol[i] = MATCH
        if a >= mdp.lmax or h >= mdp.lmax:   # frontière : décision forcée
            pol[i] = OVERRIDE if a > h else ADOPT
    return pol


def sm1_closed_form(alpha: float, gamma: float) -> float:
    """Revenu relatif de SM1 (Eyal & Sirer, 2014)."""
    num = alpha * (1 - alpha) ** 2 * (4 * alpha + gamma * (1 - 2 * alpha)) - alpha ** 3
    den = 1 - alpha * (1 + (2 - alpha) * alpha)
    return num / den
