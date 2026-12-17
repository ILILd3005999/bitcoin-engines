# Bitcoin Lab — deux moteurs de calcul scientifique

**Ilyasse Dounia — ESILV A5, majeure FinTech.** Version de travail `0.2.0-experimental`.

- Dépôt : https://github.com/ILILd3005999/bitcoin-engines
- Application en ligne : https://ilild3005999.github.io/bitcoin-engines/docs/index.html (les deux calculs et les trois cartes ont été essayés dans le navigateur par l'étudiant).
- [Rapport scientifique de travail (PDF)](rapport/Bitcoin_Lab_Rapport.pdf).

## État de validation

Le moteur 2 (option A) fonctionne et reproduit trois cas de la table 2 de Sapirshtein et al., à T=95 et epsilon=10^-5. Les 12 cas d'exploration et 6 de stabilité sont exportés. Le moteur 1 est un **prototype**, car l'article Zenodo v2 n'a pas pu être consulté : il retrouve deux des trois repères, mais donne 5,641870 contre 5,693999 pour q=0,4 et z=6. La règle de départage, les conditions d'horizon et beta ne peuvent pas être certifiées conformes à l'Algorithme 1. La stabilité empirique n'est pas la borne beta. Ne pas présenter cette version comme une remise scientifique complète.

## Démarrage rapide (Windows)

Installer Node.js 22 LTS (ou version récente compatible) : https://nodejs.org/. Python 3 sert uniquement pour le serveur local, les figures et le test navigateur. Les deux moteurs JavaScript n'ont aucune dépendance externe.

Depuis la racine du dépôt :

```powershell
node --test validation/tests.mjs
node validation/exports.mjs
node validation/cli.mjs double q=0.3 z=3
node validation/cli.mjs mining alpha=0.35 gamma=0.5 lmax=30
node experiences/run.mjs
node experiences/run.mjs --references
py -m http.server 8000 --directory docs
```

Ouvrir http://localhost:8000/ dans le navigateur. Les moteurs tournent dans un Web Worker, les exports sont JSON et CSV. Les expériences de référence à T=95 sont plus lentes. Pour les figures, installer `matplotlib==3.10.8` (ou environnement compatible) et lancer `py experiences/figures.py`. Pour la vérification navigateur : `py -m pip install playwright==1.56.0`, `py -m playwright install chromium`, `py validation/browser_check.py`. Le test automatisé en navigateur local reste à exécuter (navigation locale bloquée dans l'environnement de génération). Le site déployé a été essayé manuellement : v = 4,980391 pour q=0,30, z=3 ; revenu = 43,01765 % pour alpha=0,35, gamma=0,5, Lmax=30 ; trois cartes affichées. Le test d'intégration Node des exports JSON/CSV a réussi (2 237 états pour cet exemple), avec DOM et Worker simulés ; il ne valide pas à lui seul le téléchargement Chrome. Le code de calcul est partagé entre Node et navigateur (pas deux copies).

## Structure

| Chemin | Rôle |
|---|---|
| `docs/engines.mjs` | Moteurs scientifiques communs à Node et au navigateur |
| `docs/index.html`, `style.css`, `app.mjs`, `worker.mjs` | Interface à deux onglets |
| `validation/tests.mjs` | 12 tests unitaires et non-régression (dont un test de signalement de l'écart moteur 1) |
| `validation/exports.mjs` | Test d'intégration des exports (DOM et Worker simulés, moteurs réels) |
| `validation/browser_check.py` | Vérification locale navigateur/Node et exports |
| `validation/results/` | Expériences JSON/CSV et figures |
| `experiences/run.mjs`, `figures.py` | Régénération des résultats |
| `rapport/` | Rapport scientifique de travail |
| `selfish/`, `tests/`, `results/`, `experiments/` | Si présents dans le dépôt initial : moteur Python précédent et résultats d'origine, conservés séparément ; non réexécutés ici. |

## Modèles et limites

**Double dépense.** q dans ]0, 0,5[, z entier 1–30, delta dans ]0,1[, B optionnel strictement positif. Horizon initial 4z+20, doublé jusqu'à la stabilité empirique ou la limite (2048 par défaut, 4096 maximum). Induction par diagonales avec mémoire O(n) et temps O(n²). Dinkelbach sur P/L ; départage provisoire par probabilité de succès en cas d'égalité numérique. Ce n'est pas une implémentation validée de l'Algorithme 1 de [1]. La sortie `complete=false` et `beta=null` sont intentionnelles.

**Minage optimal.** alpha dans ]0,0,5[, gamma dans [0,1], Lmax entier 2–100, tolérances positives <1. Modèle de la table 1 de [2] ; frontière stricte adopt dans le MDP sous-payant, contrairement à la variante Python initiale qui autorisait override. Récompense linéaire (1−rho)r_a−rho r_h, itération de valeur relative amortie, dichotomie avec contrôle des résidus. Borne supérieure du modèle non tronqué calculée via le MDP sur-payant, proposition 3 et corollaire 14. Évaluation de la politique via distribution stationnaire obtenue par itération paresseuse. Les bornes sont numériques en flottants, non certifiées par arithmétique d'intervalles. Les valeurs de Lmax proches de 100 et alpha proche de 0,5 peuvent nécessiter beaucoup de temps. La limite d'itérations est 30000 (modifiable en CLI). L'interface interrompt un calcul dépassant 120 s et indique qu'il est incomplet. Les calculs ne se connectent jamais au réseau Bitcoin.

## Publication GitHub Pages

Pousser les fichiers dans la branche `main` (sans effacer le travail précédent). Dans Settings → Pages → Build and deployment, choisir Deploy from a branch, `main`, `/docs`, puis Save. Ouvrir l'URL depuis une fenêtre privée, exécuter chaque exemple et vérifier les téléchargements. Le lien direct /docs/index.html fonctionne d'après les essais de l'étudiant ; le fichier index.html à la racine permet aussi d'y accéder si Pages publie la racine. Le tag de remise ne doit être posé qu'après correction et vérification des points ouverts. `git rev-parse HEAD` identifie le commit testé.

## Références

1. C. Grunspan et R. Pérez-Marco, *Computing the critical payment of a double spend in a few backward inductions*, Zenodo v2, DOI 10.5281/zenodo.24507474 (référence imposée par l'énoncé, non accessible lors de cette implémentation).
2. A. Sapirshtein, Y. Sompolinsky et A. Zohar, *Optimal Selfish Mining Strategies in Bitcoin*, arXiv:1507.06183v2, Financial Cryptography 2016, DOI 10.1007/978-3-662-54970-4_30. Table 1, section 4, proposition 1 et table 2.
3. GitHub Docs, *What is GitHub Pages?* https://docs.github.com/pages/getting-started-with-github-pages/what-is-github-pages

## Contribution et utilisation de l'IA

Version de travail développée avec assistance d'outils d'IA (Claude pour la version Python initiale, ChatGPT pour la nouvelle implémentation JavaScript, l'interface, les expériences, les tests et le rapport). Le code JavaScript réimplémente le modèle scientifique et s'appuie sur le dépôt initial pour comparer les choix d'architecture. Les vérifications réellement effectuées sont les tests Node et expériences consignés dans `validation/`. L'étudiant doit relire, comprendre, corriger les écarts et compléter sa déclaration personnelle conformément à la consigne.

L'aperçu autonome `Bitcoin_Lab_Apercu.html` est généré par `node experiences/preview.mjs`. Il contient les mêmes sources et permet un essai sans serveur (si les Web Workers Blob sont autorisés par le navigateur). Il n'a pas été testé dans le navigateur de génération, pour la même raison que le site. Les dépendances de génération du rapport sont ReportLab, Pillow et les polices DejaVu (le PDF est déjà fourni).
