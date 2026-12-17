# Bitcoin Lab — deux moteurs de calcul scientifique

**Ilyasse Dounia — ESILV A5, majeure FinTech.** Version 1.0.0.

- Code : https://github.com/ILILd3005999/bitcoin-engines
- Application : https://ilild3005999.github.io/bitcoin-engines/docs/index.html
- [Rapport scientifique (PDF)](rapport/Bitcoin_Lab_Rapport.pdf)

## Remise du projet — 17 décembre 2026

Bonjour,

Veuillez trouver dans ce dépôt mon projet de programmation scientifique **Bitcoin Lab — Deux moteurs de calcul pour Bitcoin**, dans le cadre de la majeure FinTech à l'ESILV (A5).

| Livrable | Accès |
|---|---|
| Application interactive | [Ouvrir les deux calculateurs](https://ilild3005999.github.io/bitcoin-engines/docs/index.html) |
| Rapport final (7 pages) | [Télécharger le PDF](https://github.com/ILILd3005999/bitcoin-engines/raw/216a4a3105f844bf9a48766f416aea12f094e39a/rapport/Bitcoin_Lab_Rapport.pdf) |
| Version de remise 1.0.0 | [Code et résultats archivés — commit 216a4a3](https://github.com/ILILd3005999/bitcoin-engines/tree/216a4a3105f844bf9a48766f416aea12f094e39a) |
| Validation automatisée | [Exécution GitHub Actions réussie](https://github.com/ILILd3005999/bitcoin-engines/actions/runs/50119450561) |
| Résultats numériques | [CSV, JSON et graphiques](https://github.com/ILILd3005999/bitcoin-engines/tree/216a4a3105f844bf9a48766f416aea12f094e39a/validation/results) |

Le projet comprend les deux moteurs, 24 configurations d'exploration, 12 configurations de stabilité, six reproductions de référence et 13 tests unitaires. Les contrôles Chromium confirment l'identité des résultats navigateur/Node sur les deux exemples, les exports JSON et CSV et le signalement d'une entrée invalide. Les limites numériques et l'assistance IA sont documentées ci-dessous et dans le rapport.

Cordialement,  
Ilyasse Dounia — ESILV A5, majeure FinTech

> Le commit de remise ci-dessus identifie la version scientifique complète, indépendamment des modifications ultérieures de documentation. Les répertoires historiques `selfish/`, `tests/`, `results/`, `experiments/` et `report/` sont conservés pour traçabilité ; ils ne constituent pas les livrables finaux. Utiliser `docs/`, `validation/` et `rapport/`.

## Validation scientifique

Les deux moteurs reproduisent les trois repères respectifs des articles [1] et [2]. Pour le moteur 1, l'article et les programmes complémentaires ont été consultés : les valeurs obtenues à δ=10⁻¹⁰ sont 4,2631578947 ; 4,9803913650 ; 5,6939991523, identiques à celles du programme `compute.py` des auteurs aux chiffres affichés (horizons 96, 512, 2816 ; 6, 12, 14 inductions). La borne β est calculée selon la proposition 3.2. Les erreurs d'arrondi ne sont pas certifiées. Les expériences couvrent 12 configurations par moteur et deux études de stabilité par moteur. Les résultats, temps et paramètres figurent dans `validation/results/`.

## Démarrage rapide (Windows)

Node.js 22 et Python 3.12 recommandés. Aucune dépendance externe pour les moteurs JavaScript.

```powershell
node --test validation/tests.mjs
node validation/exports.mjs
node validation/cli.mjs double q=0.3 z=3
node validation/cli.mjs mining alpha=0.35 gamma=0.5 lmax=30
node experiences/run.mjs --references
py -m http.server 8000 --directory docs
```

Ouvrir http://localhost:8000/. Pour régénérer les figures et le rapport, installer `matplotlib==3.10.8 reportlab==4.4.4 pillow==12.0.0` puis lancer `py experiences/figures.py` et `py rapport/build_report.py` (polices DejaVu Sans requises ; script prévu pour Linux). Le PDF est fourni. Pour le test navigateur : `py -m pip install playwright==1.56.0`, `py -m playwright install chromium`, `py validation/browser_check.py`. Le code de calcul est exactement le même dans Node et le navigateur. Les vérifications GitHub Actions sont accessibles dans l'onglet Actions.

## Organisation

| Chemin | Contenu |
|---|---|
| docs/engines.mjs | Deux moteurs scientifiques |
| docs/index.html, app.mjs, worker.mjs, style.css | Interface et exports |
| validation/tests.mjs | 13 tests unitaires et non-régression |
| validation/exports.mjs | Test des exports avec DOM et Worker simulés |
| validation/browser_check.py | Test Chromium réel et comparaison Node |
| validation/results/ | Résultats CSV/JSON et figures |
| experiences/run.mjs, figures.py | Régénération des expériences |
| rapport/ | Rapport PDF et générateur |
| selfish/, tests/, results/, experiments/ | Ancienne version Python conservée pour traçabilité, non utilisée par le site |

## Modèles et limites

**Double dépense.** Modèle HT4 de [1], états (a,h), actions Toss, Crush si a>h≥z, Abandon. Toss initial imposé. Induction sur a+h≤n, départage Toss en cas d'égalité avec Abandon. Dinkelbach : θ←P/L, horizon initial 4z+20 et doublement en conservant θ. L'arrêt interne est relatif (10⁻¹⁵ par défaut), β=(n+1/θ)√(q/p)(4pq)^(n/2)/(q(p−q)). La borne vₙ/(1+β)≤v*≤vₙ est mathématique en arithmétique exacte ; ni l'arrêt flottant ni l'arrondi ne sont certifiés. Domaine : 0<q<0,5, entier z de 1 à 30, 0<δ<1, B optionnel positif, horizon maximal 2048 par défaut (4096 possible). En cas de limite ou de non-convergence, complete=false.

**Minage optimal.** Option A de [2] : MDP tronqués, frontière adopt, transformation du ratio en récompense linéaire, dichotomie et itération de valeur relative. Revenu calculé par distribution stationnaire, borne haute via MDP sur-payant. Domaine : 0<α<0,5, 0≤γ≤1, Lmax entier 2–100, tolérances positives <1. L'interface limite les calculs à 120 s et indique les résultats incomplets. Les bornes sont évaluées en flottants, non certifiées par intervalles. Aucun calcul ne se connecte au réseau Bitcoin.

## Publication et reproductibilité

GitHub Pages héberge les fichiers statiques ; index.html à la racine redirige vers docs/index.html. Ouvrir le site en navigation privée, lancer les deux exemples et vérifier les téléchargements. Le commit de remise est identifié dans la section Remise ci-dessus et par l'empreinte SHA-256 du moteur dans le rapport. Les données générées sont associées à la version et au commit de calcul dans les métadonnées.

## Références

1. C. Grunspan et R. Pérez-Marco, *Computing the critical payment of a double spend in a few backward inductions*, Zenodo v2, DOI 10.5281/zenodo.24507474, §§2–4, proposition 3.2, algorithme 1, table 1 et programmes complémentaires (comparaison locale).
2. A. Sapirshtein, Y. Sompolinsky et A. Zohar, *Optimal Selfish Mining Strategies in Bitcoin*, arXiv:1507.06183v2, Financial Cryptography 2016, DOI 10.1007/978-3-662-54970-4_30.
3. GitHub Docs, *What is GitHub Pages?*

## Contribution et utilisation de l'IA

Claude a assisté la première version Python ; ChatGPT a assisté la réimplémentation JavaScript, l'interface, les tests, les expériences, le rapport et la correction du moteur 1 à partir de [1]. Les programmes des auteurs servent de référence de comparaison ; leur code Python n'est pas redistribué. Les résultats proviennent d'exécutions effectives. L'étudiant doit relire et comprendre les algorithmes et compléter sa déclaration personnelle conformément à la consigne.
