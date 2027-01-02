# Post-mortem : Bornes de recharge électrique, où financer les prochaines ?

*Rédigé à plusieurs, sans chercher de coupable : on parle des processus, pas des personnes.*

## Rappel de l'objectif

- **Commanditaire :** SDEC Énergie, qui prépare son schéma directeur des bornes de recharge du Calvados.
- **Besoin :** savoir où sont les zones blanches, quelle puissance est disponible et à quel rythme le réseau s'est développé, avant de financer de nouvelles bornes.
- **Questions :** Q1 zones blanches, Q2 puissance, Q3 rythme de mise en service, Q4 opérateurs, Q5 accès pour tous. Deux hypothèses écrites avant tout calcul : H1, les communes rurales sont moins équipées ; H2, le rythme de mise en service accélère.
- **Données :** fichier consolidé IRVE (data.gouv.fr), version figée du 03/12/2026, et populations INSEE 2023. Calvados comparé à la France.
- **Livrables :** un notebook qui tourne de bout en bout, un tableau de bord Streamlit, un README pour tout reproduire, les journaux (questions, anomalies, décisions) et ce post-mortem. Jalons J1 à J4, marqués par les tags v0.1 à v1.0.

## Chronologie

| Semaine | Ce qui s'est passé |
| --- | --- |
| S44 (29/10) | J1 : dépôt, CI, README, règles de travail, documents de suivi, modèles d'issue et de PR. Sujet 9 retenu. Tag v0.1. |
| S45 (03/11 – 08/11) | Calvados et SDEC Énergie choisis. Colonnes des questions vérifiées, script de téléchargement. H1 et H2 écrites avant tout calcul. |
| S46 (09/11 – 12/11) | Fin de l'exploration (J2, prévu fin S44) : profil du jeu, premier indicateur de Q1, anomalie des dates, première version du tableau de bord, nettoyage, jointure de la population. Premier fichier figé, celui du 12/11. Tag v0.2 non posé. |
| S47 (16/11 – 19/11) | J3 : nettoyage terminé, Q3, téléchargement de la version figée, README « Reproduire l'analyse ». Tag v0.3 non posé. |
| S48 | Aucune fusion. |
| S49 (01/12 – 06/12) | Le fichier du 12/11 n'est plus en ligne : nouveau fichier figé du 03/12, gardé dans une Release du dépôt, et tous les chiffres recalculés. Seuils de puissance, définitions de la commune rurale, de la zone blanche et de l'accès pour tous. Analyses Q1, H1, Q5 et croisement. |
| S50 (07/12) | Puissances à 0 kW traitées, tableau de bord complet, Q2 et Q4 dans le notebook, résultats dans le README, synthèse. Présentation des tableaux de bord. |
| S51 | Aucune fusion. |
| S52 – S53 (24/12 – 29/12) | Journal des anomalies finalisé : chiffres mis à jour sur le fichier du 03/12, ANO-11 à ANO-15. Q2 passe dans `src/`. Décisions médiane contre moyenne et seuil des puissances aberrantes. |
| J4 (02/01) | README finalisé. Tags v0.2 et v0.3 posés a posteriori, puis tag v1.0. |

## Points de friction

## Ce qui a fonctionné

## Anomalies de données et de code corrigées

## Enseignements pour le Projet 2
