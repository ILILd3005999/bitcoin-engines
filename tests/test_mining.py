"""Tests du moteur 2 (minage optimal, option A). Lancer : python -m pytest tests -v"""
import numpy as np
import pytest

from selfish.mdp import ACTIONS, SelfishMiningMDP, validate_params
from selfish.solver import (evaluate_policy, honest_policy, sm1_closed_form, sm1_policy, solve)

CASES = [(0.1, 0.0), (0.3, 0.5), (0.4, 1.0), (0.25, 0.25)]


@pytest.mark.parametrize("alpha,gamma", CASES)
def test_transition_probabilities_sum_to_one(alpha, gamma):
    mdp = SelfishMiningMDP(alpha, gamma, 12)
    for k in range(len(ACTIONS)):
        row_sums = np.asarray(mdp.P[k].sum(axis=1)).ravel()
        assert np.allclose(row_sums[mdp.mask[k]], 1.0, atol=1e-12)
        assert np.allclose(row_sums[~mdp.mask[k]], 0.0)


def test_admissible_actions():
    mdp = SelfishMiningMDP(0.3, 0.5, 6)
    for (a, h, f) in mdp.states:
        acts = mdp.admissible((a, h, f))
        assert 0 in acts                              # adopt toujours possible
        assert (1 in acts) == (a > h)                 # override seulement si a > h
        if 2 in acts:                                 # match : fork relevant et a >= h
            assert f == 1 and a >= h and a < 6 and h < 6
        if a >= 6 or h >= 6:                          # frontière : décision forcée
            assert set(acts) <= {0, 1}
    for s in mdp.states:                              # aucun état ne sort de l'espace tronqué
        assert s[0] <= 6 and s[1] <= 6


@pytest.mark.parametrize("alpha,gamma", CASES)
def test_honest_mining_recovers_alpha(alpha, gamma):
    mdp = SelfishMiningMDP(alpha, gamma, 12)
    rho, _, _ = evaluate_policy(mdp, honest_policy(mdp))
    assert rho == pytest.approx(alpha, abs=1e-12)


def test_sm1_matches_closed_form():
    """SM1 évalué dans le MDP converge vers la forme close d'Eyal-Sirer quand lmax croît."""
    mdp = SelfishMiningMDP(0.3, 0.5, 60)
    rho, _, _ = evaluate_policy(mdp, sm1_policy(mdp))
    assert rho == pytest.approx(sm1_closed_form(0.3, 0.5), abs=1e-6)


@pytest.mark.parametrize("alpha,gamma", [(0.3, 0.5), (0.4, 0.0), (0.35, 1.0)])
def test_optimum_dominates_honest_and_sm1(alpha, gamma):
    res = solve(alpha, gamma, 25, eps=1e-6)
    mdp = SelfishMiningMDP(alpha, gamma, 25)
    sm1, _, _ = evaluate_policy(mdp, sm1_policy(mdp))
    assert res.complete
    assert res.rho_hat >= alpha - 1e-9
    assert res.rho_hat >= sm1 - 1e-9
    assert res.rho_lo - 1e-9 <= res.rho_hat <= res.rho_hi + 1e-9   # cohérence bornes / politique


def test_no_gain_below_threshold():
    """Avec gamma = 0 et alpha = 0,1, le minage honnête est optimal."""
    res = solve(0.1, 0.0, 25)
    assert res.rho_hat == pytest.approx(0.1, abs=1e-6)


def test_revenue_non_decreasing_in_lmax():
    r1 = solve(0.35, 0.5, 8).rho_hat
    r2 = solve(0.35, 0.5, 16).rho_hat
    assert r2 >= r1 - 1e-9


@pytest.mark.parametrize("alpha,gamma,lmax", [(0.0, 0.5, 10), (0.5, 0.5, 10), (0.3, -0.1, 10),
                                              (0.3, 1.1, 10), (0.3, 0.5, 1), (0.3, 0.5, 2.5)])
def test_invalid_domains_rejected(alpha, gamma, lmax):
    with pytest.raises(ValueError):
        validate_params(alpha, gamma, lmax)


# ---------------------------------------------------------------- reproduction (non-régression)
from tests.reference.sapirshtein_table4 import TABLE4  # noqa: E402
from selfish.mdp import IRRELEVANT  # noqa: E402

LETTER = {"adopt": "a", "override": "o", "wait": "w", "match": "m"}


def test_overpaying_mdp_is_a_valid_mdp():
    mdp = SelfishMiningMDP(0.3, 0.5, 10, overpay=True)
    for k in range(len(ACTIONS)):
        row_sums = np.asarray(mdp.P[k].sum(axis=1)).ravel()
        assert np.allclose(row_sums[mdp.mask[k]], 1.0)
    for (a, h, f) in mdp.states:
        if max(a, h) >= 10:
            assert mdp.admissible((a, h, f)) == [0]      # frontière : adopt seulement


def test_upper_bound_brackets_lower_bound():
    res = solve(0.35, 0.5, 30)
    assert res.rho_hat - 1e-9 <= res.rho_ub


@pytest.mark.parametrize("alpha", [0.1, 0.25, 0.4])
def test_gamma_one_reaches_alpha_over_one_minus_alpha(alpha):
    """Proposition 1 de l'article : ρ* = α/(1-α) quand γ = 1."""
    res = solve(alpha, 1.0, 30)
    assert res.rho_hat == pytest.approx(alpha / (1 - alpha), abs=1e-5)
    assert res.rho_ub >= alpha / (1 - alpha) - 1e-9


@pytest.mark.parametrize("alpha,paper", [(0.35, 0.36650), (0.375, 0.42118), (0.4, 0.48372),
                                         (0.425, 0.55801), (0.45, 0.65177), (0.475, 0.78254)])
def test_sm1_matches_paper_table2(alpha, paper):
    """Tableau 2 (γ = 0) : revenu de SM1, arrondi à 5 décimales dans l'article."""
    assert sm1_closed_form(alpha, 0.0) == pytest.approx(paper, abs=1.5e-5)


def test_optimal_revenue_matches_paper_table2_alpha_one_third():
    """Tableau 2 : ε-OPT = 0,33705 pour α = 1/3, γ = 0 (article : T = 95, ε = 1e-5)."""
    res = solve(1 / 3, 0.0, 60, eps=1e-7)
    assert res.rho_hat == pytest.approx(0.33705, abs=2e-5)


def test_policy_matches_paper_table4():
    """Tableau 4 : politique optimale (α = 0,35, γ = 0), états irrelevant avec a, h <= 8."""
    res = solve(0.35, 0.0, 40, eps=1e-8)
    compared = 0
    for (a, h), letter in TABLE4.items():
        act = res.policy.get((a, h, IRRELEVANT))
        if act is not None:
            compared += 1
            assert LETTER[act] == letter, f"état ({a},{h}) : {LETTER[act]} au lieu de {letter}"
    assert compared >= 50
