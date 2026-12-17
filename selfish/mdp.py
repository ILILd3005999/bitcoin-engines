"""Modèle MDP du minage égoïste dans Bitcoin (Sapirshtein, Sompolinsky, Zohar, 2016).

États (a, h, fork)
    a     : nombre de blocs privés de l'attaquant au-dessus de l'ancêtre commun
    h     : nombre de blocs de la branche honnête au-dessus de l'ancêtre commun
    fork  : IRRELEVANT  le dernier bloc a été trouvé par l'attaquant (ou début de partie)
            RELEVANT    le dernier bloc a été trouvé par les honnêtes
            ACTIVE      une concurrence (match) est en cours

Actions : adopt, override, match, wait.
Récompense : couple (r_a, r_h) = blocs acceptés définitivement pour l'attaquant / les honnêtes.
Troncature : si a >= lmax ou h >= lmax, seules adopt et override (si a > h) sont permises.
"""
from __future__ import annotations

import numpy as np
import scipy.sparse as sp

ADOPT, OVERRIDE, MATCH, WAIT = 0, 1, 2, 3
ACTIONS = ["adopt", "override", "match", "wait"]
IRRELEVANT, RELEVANT, ACTIVE = 0, 1, 2
FORKS = ["irrelevant", "relevant", "active"]


def validate_params(alpha: float, gamma: float, lmax: int) -> None:
    """Contrôle du domaine d'entrée : alpha in (0, 1/2), gamma in [0, 1], lmax entier >= 2."""
    if not (0.0 < alpha < 0.5):
        raise ValueError(f"alpha doit être dans ]0, 1/2[ (reçu {alpha})")
    if not (0.0 <= gamma <= 1.0):
        raise ValueError(f"gamma doit être dans [0, 1] (reçu {gamma})")
    if int(lmax) != lmax or lmax < 2:
        raise ValueError(f"lmax doit être un entier >= 2 (reçu {lmax})")


class SelfishMiningMDP:
    """MDP tronqué. Seuls les états atteignables depuis (0, 0, irrelevant) sont conservés."""

    def __init__(self, alpha: float, gamma: float, lmax: int, overpay: bool = False):
        """overpay=False : MDP tronqué M (sous-payant, borne basse).
        overpay=True  : MDP sur-payant N de la section 4.2 de l'article (borne haute) : dans les états
        frontière, seule l'action adopt reste possible et l'attaquant reçoit une récompense qui majore
        tout ce qu'il pourrait obtenir dans le modèle non tronqué (formules (7) et (28))."""
        validate_params(alpha, gamma, lmax)
        self.alpha, self.gamma, self.lmax = float(alpha), float(gamma), int(lmax)
        self.overpay = bool(overpay)
        self._build()

    # ------------------------------------------------------------------ modèle
    def admissible(self, state):
        a, h, f = state
        acts = [ADOPT]
        if self.overpay and max(a, h) >= self.lmax:
            return acts
        if a > h:
            acts.append(OVERRIDE)
        if a >= self.lmax or h >= self.lmax:
            return acts  # frontière : décision forcée (pas de match ni wait)
        if f == RELEVANT and a >= h:
            acts.append(MATCH)
        acts.append(WAIT)
        return acts

    def _bonus(self, state):
        """Récompense (r_a, r_h) du MDP sur-payant dans un état frontière (article, éq. (7) et (28))."""
        a, h, _ = state
        A = self.alpha
        base = A * (1 - A) / (1 - 2 * A) ** 2
        if a >= h:
            return base + 0.5 * ((a - h) / (1 - 2 * A) + a + h), 0.0
        q = (A / (1 - A)) ** (h - a)
        return q * (base + (h - a) / (1 - 2 * A)), (1 - q) * h

    def outcomes(self, state, action):
        """Liste de (probabilité, état suivant, r_a, r_h)."""
        a, h, f = state
        A, G = self.alpha, self.gamma
        if action == ADOPT:
            return [(A, (1, 0, IRRELEVANT), 0, h), (1 - A, (0, 1, RELEVANT), 0, h)]
        if action == OVERRIDE:
            return [(A, (a - h, 0, IRRELEVANT), h + 1, 0),
                    (1 - A, (a - h - 1, 1, RELEVANT), h + 1, 0)]
        race = [(A, (a + 1, h, ACTIVE), 0, 0),
                (G * (1 - A), (a - h, 1, RELEVANT), h, 0),
                ((1 - G) * (1 - A), (a, h + 1, RELEVANT), 0, 0)]
        if action == MATCH:
            return race
        if action == WAIT:
            if f == ACTIVE:
                return race
            return [(A, (a + 1, h, IRRELEVANT), 0, 0), (1 - A, (a, h + 1, RELEVANT), 0, 0)]
        raise ValueError(action)

    # ------------------------------------------------------------ construction
    def _build(self):
        start = (0, 0, IRRELEVANT)
        index = {start: 0}
        states = [start]
        rows = [[] for _ in ACTIONS]
        cols = [[] for _ in ACTIONS]
        prob = [[] for _ in ACTIONS]
        ra = [[] for _ in ACTIONS]
        rh = [[] for _ in ACTIONS]
        adm = [[] for _ in ACTIONS]
        i = 0
        while i < len(states):
            s = states[i]
            for act in self.admissible(s):
                adm[act].append(i)
                for p, s2, r_a, r_h in self.outcomes(s, act):
                    if self.overpay and max(s[0], s[1]) >= self.lmax:
                        r_a, r_h = self._bonus(s)
                    if p == 0.0:
                        continue
                    if s2 not in index:
                        index[s2] = len(states)
                        states.append(s2)
                    rows[act].append(i); cols[act].append(index[s2])
                    prob[act].append(p); ra[act].append(p * r_a); rh[act].append(p * r_h)
            i += 1
        n = len(states)
        self.n, self.states, self.index = n, states, index
        self.P, self.exp_ra, self.exp_rh, self.mask = [], [], [], []
        for k in range(len(ACTIONS)):
            r = np.array(rows[k], dtype=int)
            self.P.append(sp.csr_matrix((prob[k], (r, cols[k])), shape=(n, n)))
            self.exp_ra.append(np.bincount(r, weights=ra[k], minlength=n))
            self.exp_rh.append(np.bincount(r, weights=rh[k], minlength=n))
            m = np.zeros(n, dtype=bool)
            m[adm[k]] = True
            self.mask.append(m)
