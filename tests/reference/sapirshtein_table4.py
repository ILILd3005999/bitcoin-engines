"""Tableau 4 de Sapirshtein, Sompolinsky, Zohar (FC 2016, arXiv:1507.06183) : politique optimale pour
alpha = 0,35 et gamma = 0, états (a, h, irrelevant), a, h <= 8. Retranscrit à la main depuis l'article.
'a' adopt, 'o' override, 'w' wait, '*' état non atteignable (ignoré). Lignes = a, colonnes = h."""
ROWS = [
    "*a*******",
    "wwwa*****",
    "wowwa****",
    "wwowwa***",
    "wwwowwwa*",
    "wwwwowwwa",
    "wwwwwowww",
    "wwwwwwowW".lower(),
    "wwwwwwwow",
]
TABLE4 = {(a, h): c for a, row in enumerate(ROWS) for h, c in enumerate(row) if c != "*"}
