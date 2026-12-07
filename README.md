# Bornes de recharge électrique : où financer les prochaines ?

[![CI](https://github.com/nsgarsene-coder/projet1-IRVE/actions/workflows/ci.yml/badge.svg)](https://github.com/nsgarsene-coder/projet1-IRVE/actions/workflows/ci.yml)

## Contexte

- **Commanditaire** : SDEC Énergie, syndicat départemental d'énergies du Calvados, qui prépare son schéma directeur des bornes de recharge.
- **Question posée** : « Avant de financer de nouvelles bornes, nous voulons savoir où sont les zones blanches, quelle puissance est disponible et à quel rythme le réseau s'est développé ces dernières années. »
- **Sujet retenu** : annexe A, n° 9, Bornes de recharge électrique (Projet 1 DIA2, CDC-DIA2-UE01-2026).

## Questions analytiques

Version proposée, en attente de validation par le commanditaire. Détail et historique dans
[`docs/questions.md`](docs/questions.md).

1. Quelles communes n'ont aucune borne, ou trop peu pour 10 000 habitants (zones blanches) ?
2. Quelle part des bornes est lente, rapide ou ultra-rapide, et où sont les rapides ?
3. Combien de bornes sont mises en service chaque année, et le département avance-t-il plus
   ou moins vite que la France ?
4. Quels opérateurs détiennent quelle part du réseau ?
5. Quelle part des bornes est accessible à tous (voirie, 24 h/24, paiement par carte) ?

## Données

| Source | Producteur | Licence | Date de téléchargement | Périmètre retenu |
| --- | --- | --- | --- | --- |
| [Fichier consolidé des bornes de recharge (IRVE)](https://www.data.gouv.fr/fr/datasets/fichier-consolide-des-bornes-de-recharge-pour-vehicules-electriques/) | Aménageurs, consolidé par data.gouv.fr | Licence Ouverte Etalab 2.0 | 2026-12-03 (version figée) | Calvados (14) + comparaison nationale |
| [Populations de référence 2023, en vigueur au 1er janvier 2026](https://www.data.gouv.fr/datasets/populations-de-reference) | INSEE | Licence Ouverte Etalab 2.0 | 2026-11-03 | Communes du Calvados (population municipale) |

- **Version IRVE figée.** Le fichier consolidé est republié chaque jour, et data.gouv.fr ne
  garde que la version du jour. Le projet utilise la consolidation du **03/12/2026**
  (`consolidation-etalab-schema-irve-statique-v-2.3.1-20261203.csv`, 168 235 lignes), dont une
  copie est jointe à la Release
  [`donnees-irve-20261203`](https://github.com/nsgarsene-coder/projet1-IRVE/releases/tag/donnees-irve-20261203)
  du dépôt. `python -m src.download` la télécharge et vérifie son empreinte SHA-1, pour que tout
  le monde obtienne les mêmes chiffres. Voir `docs/decisions.md`.
- **Pas de données dans Git** (`data/` est dans `.gitignore`). `python -m src.download` les
  récupère dans `data/raw/` et note l'URL, la date et la taille de chaque fichier dans
  `data/raw/sources.csv`.
- **Fichiers produits :**

| Fichier | Produit par | Contenu |
| --- | --- | --- |
| `data/raw/irve_consolide.csv` | `src.download` | Points de charge, France entière (brut) |
| `data/raw/DS_POPULATIONS_REFERENCE_2023_data.csv` | `src.download` (extrait du zip INSEE) | Populations de référence par commune |
| `data/raw/sources.csv` | `src.download` | Journal des téléchargements |
| `data/processed/irve_nettoye.parquet` | `src.cleaning` | Données nettoyées, avec la population de la commune |

## Installation

Python 3.11 ou plus. Toutes les commandes se lancent **depuis la racine du dépôt**.

```bash
git clone https://github.com/nsgarsene-coder/projet1-IRVE.git
cd projet1-IRVE
python -m venv .venv
source .venv/bin/activate        # Windows (PowerShell) : .venv\Scripts\Activate.ps1
pip install -r requirements.txt  # pour relancer l'analyse
```

Pour contribuer au code, installer en plus les outils de développement :

```bash
pip install -r requirements-dev.txt
pre-commit install               # active les vérifications à chaque commit
```

## Vérifier avant de pousser

Les mêmes vérifications que la CI :

```bash
ruff check .
ruff format --check .
pytest
```

## Reproduire l'analyse

Avec l'environnement `.venv` activé, depuis la racine du dépôt, dans cet ordre :

| Étape | Commande | Résultat attendu |
| --- | --- | --- |
| 1. Télécharger les données | `python -m src.download` | `data/raw/irve_consolide.csv` (environ 116 Mo) et les populations INSEE extraites dans `data/raw/` |
| 2. Nettoyer et joindre la population | `python -m src.cleaning` | `data/processed/irve_nettoye.parquet`, avec le nombre de lignes avant et après nettoyage et le contrôle de la jointure |
| 3. Relancer l'analyse | `jupyter notebook notebooks/01_exploration.ipynb`, puis *Kernel > Restart & Run All* | Le notebook tourne de bout en bout sans erreur |
| 4. Ouvrir le tableau de bord | `streamlit run app/dashboard.py` | Le tableau de bord s'ouvre dans le navigateur (http://localhost:8501) |

Les étapes 1 et 2 ne sont à faire qu'une fois. Il faut les relancer si `data/` a été supprimé.

> ⚠️ **État au 03/12/2026** : le tableau de bord lit `data/processed/irve_calvados.parquet`,
> que le nettoyage ne produit pas encore. En attendant, il affiche des **données de
> démonstration générées au hasard**, pas les vraies bornes. Ses chiffres ne doivent pas être cités.

**En cas de problème**

- `CERTIFICATE_VERIFY_FAILED` au téléchargement : un antivirus inspecte probablement le trafic
  HTTPS (c'est le cas d'Avast). Ajoutez `github.com`, `objects.githubusercontent.com` et
  `api.insee.fr` aux exceptions de son agent Web, ou désactivez temporairement l'analyse HTTPS.
- `ValueError: … SHA-1 …` au téléchargement : le fichier reçu n'est pas la version figée
  (téléchargement corrompu). Le fichier est supprimé ; relancez `python -m src.download`.
- `ModuleNotFoundError: No module named 'src'` : la commande a été lancée hors de la racine du
  dépôt, ou sans `python -m`.
- `FileNotFoundError` sur `irve_consolide.csv` ou `irve_nettoye.parquet` : l'étape précédente
  n'a pas été lancée.

## Structure du dépôt

```
├── app/                      # tableau de bord Streamlit
├── data/raw/                 # données brutes, non versionnées
├── data/processed/           # données nettoyées, non versionnées
├── docs/                     # questions, anomalies, décisions, post-mortem
├── notebooks/                # notebook d'analyse
├── src/                      # fonctions partagées par le notebook et le tableau de bord
├── tests/                    # tests pytest des fonctions de src/
└── .github/                  # CI, modèles d'issue et de pull request
```

Ajouts par rapport à l'annexe B : `tests/`, `requirements-dev.txt`, `pyproject.toml` (configuration ruff et pytest), `.pre-commit-config.yaml`, `.github/`.

## Résultats principaux

Sur le fichier figé du 03/12/2026, Calvados comparé à la France. Détail et graphiques dans
`notebooks/01_exploration.ipynb`.

- **Q1, zones blanches** : le Calvados compte **26,0 points de charge pour 10 000 habitants,
  contre 22,7 en France**. Mais **295 communes sur 526 (56,1 %) n'en ont aucun** : ces zones
  blanches regroupent 110 444 habitants (15,6 %) et sont de petites communes (la plus peuplée
  compte 2 613 habitants). 39 communes d'au moins 2 000 habitants sont équipées, mais moins que
  la moyenne française.
- **Q2, puissance** : **deux points sur trois sont lents** (≤ 22 kW : 67,2 %), 22,2 % sont
  rapides et **10,5 % ultra-rapides** (≥ 150 kW), contre 14,4 % d'ultra-rapides en France
  (points de puissance connue). Le réseau du SDEC Énergie n'a que 2,1 % d'ultra-rapides :
  171 des 194 points ultra-rapides appartiennent à d'autres aménageurs. Les points de plus de
  22 kW se regroupent autour de Caen, sur la côte et dans les villes moyennes ; les communes
  rurales en ont 21,5 % pour 32,2 % des habitants.
- **Q3, rythme de mise en service** : le Calvados a mis en service en moyenne **134 points de
  charge par an en 2022-2025, contre 7,75 en 2018-2021**, soit 17 fois plus ; la France est
  passée de 3 383 à 14 190 par an (4,2 fois plus). Dans les deux cas, le pic est en 2023 et le
  rythme baisse depuis. **H2 est confirmée.**
- **Q4, opérateurs** : **un opérateur, Load Stations (réseau du SDEC Énergie), exploite 60,4 %
  des points** du Calvados ; suivent Tesla (4,8 %), Qovoltis (4,7 %), Lidl (3,8 %) et Izivia
  (3,7 %). Les 3 premiers opérateurs ont 69,9 % des points, contre 23,8 % en France : le réseau
  public structure l'offre du département, et ses choix de puissance (Q2) et de paiement (Q5)
  pèsent sur 6 points sur 10.
- **Q5, accès pour tous** : **16,9 % des points sont accessibles à tous** (accès libre,
  24 h/24, paiement par carte), contre 26,8 % en France. Ce qui bloque, c'est le paiement par
  carte (17,6 % contre 30,5 %) : le réseau du SDEC Énergie (1 117 points, 60 % du département)
  n'en déclare aucun. Sans le SDEC, la part monte à 42,8 %.
- **H1, communes rurales** : **H1 est confirmée** (médiane de 0,0 point pour 10 000 habitants
  dans les communes rurales, contre 21,1 dans les urbaines) : deux communes rurales sur trois
  n'ont aucune borne. Le tourisme est un facteur de confusion : 6 des 10 communes les mieux
  équipées (d'au moins 1 000 habitants) sont des communes touristiques de la côte. C'est un
  lien, pas une cause.

## Limites

Le détail de chaque anomalie est dans [`docs/anomalies.md`](docs/anomalies.md).

- **Données déclaratives** : le fichier réunit ce que les aménageurs ont déclaré. Une borne
  non déclarée n'existe pas pour l'analyse, et rien ne garantit qu'une borne déclarée
  fonctionne.
- **Une photo à une date** : la consolidation du 03/12/2026, figée. Les bornes déclarées après
  cette date n'y sont pas.
- **Dates de mise en service (ANO-01)** : lisibles pour 94,3 % des points du Calvados, mais
  seulement 55,1 % en France. Les volumes nationaux par année sont donc sous-estimés.
- **Dates 2026 du SDEC Énergie (ANO-08)** : 1 111 des 1 117 points du SDEC sont datés de 2026,
  sans doute une redéclaration de son réseau. L'ancienneté réelle de ce réseau est inconnue, et
  les années 2016 à 2025 du Calvados sont sous-estimées d'autant.
- **Code commune (ANO-05, ANO-06)** : 44,8 % des points français n'ont pas de code INSEE et
  sont absents des calculs par commune. Dans le Calvados, 41 points ont un code postal à la
  place du code INSEE et n'ont pas de population.
- **Doublons (ANO-02)** : un même point peut être déclaré plusieurs fois ; on garde une seule
  ligne par point de charge (168 235 lignes, 154 545 points).
- **Descriptif seulement** : les chiffres montrent ce qui s'est passé, pas pourquoi. Aucune
  conclusion causale n'est tirée.

## Extensions de périmètre

*(Toute source ou question ajoutée, avec la date de validation par le commanditaire.)*

## Équipe

| Nom | Rôle | GitHub |
| --- | --- | --- |
| *Mohamed Ali BAMBA* | Chef de projet |https://github.com/Ali77225 |
|MALTA TENDE Gertrude Arianne | Responsable données |https://github.com/maltaarianne6-sudo |
|N’SOUGAN Kossigan Arsene | Responsable dépôt |https://github.com/nsgarsene-coder |
| Etoune Dieudonne | Responsable restitution |https://github.com/dicoretoune5-maker |

Règles de travail : [`CONTRIBUTING.md`](CONTRIBUTING.md).
