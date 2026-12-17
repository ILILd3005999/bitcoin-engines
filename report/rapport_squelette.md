# Deux moteurs de calcul pour Bitcoin : double dépense et minage optimal

**Auteur(s) :** _à compléter_ — **Majeure FinTech, devoir du 26 novembre 2026**
**Dépôt GitHub :** _à compléter_ — **Application(s) en ligne :** _à compléter_ — **Commit :** _à compléter_

> Squelette à rédiger avec tes propres mots (6 à 8 pages hors annexes). Les chiffres du moteur 2 ci-dessous sont issus des fichiers de `results/`. Les parties marquées _à faire_ dépendent du moteur 1 et de l'interface web, pas encore réalisés.

## 1. Introduction et différence entre les deux modèles
_À faire._ Points à traiter : double dépense unique comparée au minage honnête [1] (décision d'arrêt optimal, paramètre q, z confirmations, résultat en récompenses de bloc) contre politique de minage à long terme [2] (MDP, paramètres α et γ, résultat = revenu relatif sans unité). Rappeler que le revenu relatif est un rapport de récompenses cumulées, pas une moyenne de ratios.

## 2. Moteur 1 — cagnotte critique (_à faire_)
Modèle, induction rétrograde, Dinkelbach, critère de troncature β, distinction entre la borne de troncature et les erreurs d'arrondi flottant.

## 3. Moteur 2 — minage optimal (option A, Sapirshtein et al. [2])
### 3.1 Modèle
États (a, h, fork) avec fork ∈ {irrelevant, relevant, active} ; actions adopt, override, match, wait ; transitions et récompenses du tableau 1 de [2]. Frontière : pour max(a, h) = Lmax, seules adopt et override (si a > h) sont admissibles ; l'article n'autorise que adopt dans son MDP sous-payant (écart documenté dans le README).

### 3.2 Algorithme
Transformation (1−p)·r_a − p·r_h ; g(p) strictement décroissante, g(p) ≥ 0 si et seulement si ρ* ≥ p ; dichotomie ; itération de valeur relative avec transformation d'apériodicité (τ = 1/2) et démarrage à chaud entre deux pas.

### 3.3 Contrôle d'erreur
1. Bornes sur le gain de chaque MDP : min(Tv − v) ≤ g ≤ max(Tv − v).
2. Le MDP tronqué donne une borne basse du modèle non tronqué (restriction des stratégies).
3. Le MDP sur-payant (section 4.2 de [2]) donne une borne haute : ρ_ub = ρ_lo + 2u.
4. Le revenu ρ̂ affiché est celui de la politique extraite, évalué exactement par la distribution stationnaire ; il est cohérent avec l'encadrement (testé).
Limite : arithmétique flottante, sans certification par intervalles.

### 3.4 Résultats (Lmax = 40, ε = 10⁻⁶)
| α | γ | ρ̂ | α (honnête) | ρ̂ − α | borne haute (non tronqué) | états | temps (s) |
|---|---|---|---|---|---|---|---|
| 0.10 | 0.0 | 0.100000 | 0.10 | -0.000000 | 0.100000 | 3981 | 0.706 |
| 0.20 | 0.0 | 0.200000 | 0.20 | -0.000000 | 0.200000 | 3981 | 1.019 |
| 0.30 | 0.0 | 0.300000 | 0.30 | +0.000000 | 0.300000 | 3981 | 1.76 |
| 0.40 | 0.0 | 0.488245 | 0.40 | +0.088245 | 0.490992 | 3981 | 4.045 |
| 0.10 | 0.5 | 0.100000 | 0.10 | -0.000000 | 0.100000 | 3981 | 0.709 |
| 0.20 | 0.5 | 0.200000 | 0.20 | -0.000000 | 0.200000 | 3981 | 1.087 |
| 0.30 | 0.5 | 0.326874 | 0.30 | +0.026874 | 0.326876 | 3981 | 1.862 |
| 0.40 | 0.5 | 0.572507 | 0.40 | +0.172507 | 0.574083 | 3981 | 4.312 |
| 0.10 | 1.0 | 0.111111 | 0.10 | +0.011111 | 0.111111 | 3981 | 0.717 |
| 0.20 | 1.0 | 0.250000 | 0.20 | +0.050000 | 0.250000 | 3981 | 0.336 |
| 0.30 | 1.0 | 0.428571 | 0.30 | +0.128571 | 0.428574 | 3981 | 1.769 |
| 0.40 | 1.0 | 0.666667 | 0.40 | +0.266667 | 0.669006 | 3981 | 4.271 |

Figures : `results/mining_rho_vs_alpha.png`, `results/policy_map_a35_g000.png`, `results/policy_map_a35_g050.png`, `results/policy_map_a40_g000.png`.

**À interpréter (_à faire_) :** pour γ = 0 et γ = 0,5, ρ̂ = α aux petites valeurs de α (le minage honnête est optimal) ; un gain apparaît plus haut. Pour γ = 1, ρ̂ = α/(1−α) (proposition 1 de [2]). Distinguer un gain visible (par exemple +0,088 à α = 0,4, γ = 0) d'un écart de l'ordre de l'incertitude numérique (ρ̂ − α de l'ordre de 10⁻¹⁷ pour les cas où l'honnête est optimal).

**Point de méthode à mentionner.** Le seuil de rentabilité à γ = 0,5 vaut 0,25 dans le modèle standard (identique à SM1, figure 2 de [2]). La valeur 0,2321 de l'article correspond à la variante « 50-50 » (choix aléatoire entre deux chaînes de même longueur, section 5.4), où match devient possible sans bloc préparé.

### 3.5 Stabilité en Lmax
| α | γ | Lmax | ρ̂ | borne haute (non tronqué) | temps (s) |
|---|---|---|---|---|---|
| 0.30 | 0.5 | 10 | 0.3266958 | 0.3290765 | 0.16 |
| 0.30 | 0.5 | 20 | 0.3268737 | 0.3270161 | 0.468 |
| 0.30 | 0.5 | 40 | 0.3268739 | 0.3268756 | 1.82 |
| 0.40 | 0.0 | 10 | 0.4763587 | 0.6828087 | 0.241 |
| 0.40 | 0.0 | 20 | 0.4858829 | 0.5012039 | 0.84 |
| 0.40 | 0.0 | 40 | 0.4882446 | 0.4909916 | 3.962 |
| 0.40 | 0.0 | 80 | 0.4886454 | 0.4888654 | 27.076 |

Lecture : à α = 0,4, γ = 0, ρ̂ passe de 0,4764 (Lmax = 10) à 0,4886 (Lmax = 80), alors que la borne haute se resserre de 0,683 à 0,4889. La convergence en Lmax est lente quand α est proche de 0,5.
_Étude de H pour PTO : sans objet avec l'option A._

## 4. Validation
34 tests automatiques : domaines d'entrée, somme des probabilités de transition, admissibilité des actions, ρ = α pour le minage honnête, SM1 contre la forme close d'Eyal-Sirer, optimum ≥ SM1, monotonie en Lmax, cohérence des bornes.
Reproduction de [2] : tableau 2 (α = 1/3, γ = 0 : 0,337051 contre 0,33705 ; SM1 pour α de 0,35 à 0,475), proposition 1 (γ = 1), tableau 4 (59 actions sur 59 identiques). _Reproduction du moteur 1 : à faire._

## 5. Architecture et publication (_à faire_)
## 6. Précision, performances et limites
Temps de calcul pour Lmax = 40 : de 0,3 à 4,3 s selon α ; Lmax = 80 : environ 27 s à α = 0,4.
## 7. Déclaration d'usage d'outils d'IA
**À rédiger par les auteurs, conformément à l'énoncé :** outils utilisés, parties concernées, vérifications effectuées.

## Références
[1] C. Grunspan, R. Pérez-Marco, *Computing the critical payment of a double spend in a few backward inductions*, Zenodo, v2, 2026. DOI 10.5281/zenodo.24507474.
[2] A. Sapirshtein, Y. Sompolinsky, A. Zohar, *Optimal Selfish Mining Strategies in Bitcoin*, Financial Cryptography 2016. arXiv:1507.06183.
[3] R. Bar-Zur, I. Eyal, A. Tamar, *Efficient MDP Analysis for Selfish-Mining in Blockchains*, AFT 2020.
[4] GitHub Docs, *What is GitHub Pages?*
