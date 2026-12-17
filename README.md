# Deux moteurs de calcul pour Bitcoin — Majeure FinTech

> **État actuel du dépôt : moteur 2 terminé (Python), moteur 1 et interface web à venir.**
> Voir « Limites connues » en bas de page.

**Contributeurs :** _à compléter_
**Liens des applications :** _à compléter après déploiement sur GitHub Pages_
**Commit du rendu :** _à compléter (tag Git)_

## Contenu

| Dossier | Rôle |
|---|---|
| `selfish/` | Moteur 2 : MDP du minage égoïste (`mdp.py`), solveur et bornes (`solver.py`) |
| `experiments/` | Scripts qui régénèrent les tableaux, figures et exports |
| `tests/` | Tests automatiques et cas de reproduction (`tests/reference/`) |
| `results/` | CSV, JSON, figures et tableaux Markdown générés |
| `report/` | Squelette du rapport |

## Installation et lancement

```bash
pip install -r requirements.txt
python -m pytest tests -v                 # 34 tests, environ 20 s
python -m experiments.run_mining all      # grille, stabilité en Lmax, politiques (quelques minutes)
python -c "from selfish.solver import solve; r = solve(0.35, 0.5, 40); print(r.rho_hat, r.rho_lo, r.rho_hi, r.rho_ub)"
```

## Moteur 2 — minage optimal (option A : Sapirshtein, Sompolinsky, Zohar)

* **Modèle** : états (a, h, fork), actions adopt / override / match / wait, transitions et récompenses du tableau 1 de [2].
* **Objectif** : ρ = E[R_a] / (E[R_a] + E[R_h]), rapport des récompenses cumulées. Évalué exactement pour une politique par la distribution stationnaire de la chaîne induite.
* **Algorithme** : récompense linéaire (1−p)·r_a − p·r_h, dichotomie sur p, itération de valeur relative pour chaque p.
* **Contrôle d'erreur** :
  1. bornes sur le gain moyen de chaque MDP, `min(Tv−v) ≤ g ≤ max(Tv−v)`, qui donnent un encadrement `[rho_lo, rho_hi]` du MDP tronqué ;
  2. borne basse du modèle non tronqué : le MDP tronqué restreint les stratégies ;
  3. **borne haute du modèle non tronqué** : MDP sur-payant de la section 4.2 de [2] (Prop. 3, Cor. 14), `rho_ub = rho_lo + 2u`.
* **Écart connu avec l'article** : à la frontière (max(a, h) = Lmax), l'article n'autorise que adopt dans le MDP sous-payant ; ici override reste permis quand a > h. La valeur obtenue reste une borne basse valide et au moins égale à celle de l'article.

### Reproduction de l'article (tests de non-régression)

| Référence [2] | Attendu | Obtenu |
|---|---|---|
| Tableau 2, α = 1/3, γ = 0, ε-OPT | 0,33705 | 0,337051 (Lmax = 60) |
| Tableau 2, revenu de SM1, α de 0,35 à 0,475, γ = 0 | 0,36650 … 0,78254 | forme close d'Eyal-Sirer, écart ≤ 1,5·10⁻⁵ |
| Proposition 1, γ = 1 | ρ* = α/(1−α) | retrouvé pour α ∈ {0,1 ; 0,25 ; 0,4} |
| Tableau 4, politique optimale α = 0,35, γ = 0, états irrelevant, a, h ≤ 8 | 59 actions | 59 sur 59 identiques |

Le tableau 4 a été retranscrit à la main depuis [2] (`tests/reference/sapirshtein_table4.py`) : à relire avant de le citer.

### Résultats sur les 12 couples (Lmax = 40, ε = 1e-6)

Voir `results/mining_12_cases.md`, `results/mining_rho_vs_alpha.png` et `results/policy_map_*.png`.
Exports de politique : `results/policy_*.csv` et `results/policy_*.json` (paramètres inclus).

## Références

1. C. Grunspan, R. Pérez-Marco, *Computing the critical payment of a double spend in a few backward inductions*, Zenodo, v2, 2026. DOI 10.5281/zenodo.24507474.
2. A. Sapirshtein, Y. Sompolinsky, A. Zohar, *Optimal Selfish Mining Strategies in Bitcoin*, FC 2016. arXiv:1507.06183.
3. R. Bar-Zur, I. Eyal, A. Tamar, *Efficient MDP Analysis for Selfish-Mining in Blockchains*, AFT 2020.
4. GitHub Docs, *What is GitHub Pages?*

## Déclaration d'usage d'outils d'IA

**À compléter par les auteurs, conformément à l'énoncé.** Indiquer quels outils ont été utilisés, pour quelles parties, et comment les productions ont été vérifiées.

## Limites connues

* **Moteur 1 (double dépense) : non implémenté.** L'Algorithme 1 de [1] n'a pas pu être lu (PDF Zenodo inaccessible hors téléchargement manuel) ; il ne sera pas reconstitué de mémoire.
* **Interface web : non réalisée.** Il manque l'application navigateur, l'hébergement et la vérification d'équivalence avec la version locale.
* Arithmétique flottante sans certification par intervalles : les bornes sont rigoureuses en arithmétique exacte, pas en flottant.
* La convergence en Lmax est lente quand α s'approche de 0,5 (voir `results/mining_stability_lmax.md`).
