# Journal des anomalies

Chaque anomalie trouvée dans les données ou le code est consignée ici, dans la même pull
request que son traitement. Une fiche par anomalie, numérotée ANO-01, ANO-02, etc.

## Modèle de fiche

### ANO-01 : *(titre court)*

- **Colonne(s) concernée(s)** : nom exact dans la source.
- **Description** : ce qui est observé, avec un exemple de valeur.
- **Ampleur** : nombre de lignes et part du total concernées.
- **Cause probable** : erreur de saisie, changement de nomenclature, secret statistique,
  doublon structurel, etc.
- **Traitement retenu** : conservé, corrigé, imputé, exclu ou signalé, avec la justification.
- **Impact sur l'analyse** : indicateurs ou conclusions affectés.


Les chiffres sont calculés sur le fichier IRVE figé du 03/12/2026, après suppression des doublons (154 545 lignes), sauf mention contraire.

## ANO-01 : date de mise en service absente ou invalide

- **Colonnes :** `date_mise_en_service`
- **Description :** la date est vide, ou fixée à une valeur antérieure à 2000 (dont `1900-01-01`), ou postérieure à la date du fichier figé (03/12/2026), ce qui est impossible dans un fichier extrait ce jour-là.
- **Ampleur :** 69 329 lignes vides sur 154 545 (44,9 %) ; 32 lignes antérieures à 2000 ; 17 lignes postérieures au 03/12/2026 (dont `2028-08-27`). La colonne `date_maj` n'a aucune valeur vide ou invalide.
- **Cause probable :** champ facultatif dans le schéma de déclaration. Les années anciennes ressemblent à une valeur par défaut. Les dates postérieures au fichier peuvent être des mises en service annoncées (hypothèse non vérifiée).
- **Traitement :** conserver les lignes dans `data/processed/` avec la date mise à vide (`NaT`) pour les 49 dates invalides (32 + 17). Ne pas imputer de date. Exclure ces lignes uniquement des calculs de la question Q3.
- **Impact :** au niveau national, la question Q3 repose sur 85 183 lignes sur 154 545 (environ 55 %) ; cette limite est écrite dans le README. Pour le Calvados, 94,3 % des dates sont lisibles (1 742 sur 1 848), donc l'impact y est faible. Les autres questions ne sont pas touchées.

## ANO-02 : même point de charge déclaré plusieurs fois

- **Colonnes :** `id_pdc_itinerance`
- **Description :** un même identifiant de point de charge apparaît sur plusieurs lignes, qui ne sont pas identiques sur toutes les colonnes.
- **Ampleur :** 154 545 identifiants distincts sur 168 235 lignes, soit 13 690 lignes en trop (8,1 %). Aucune ligne identique à 100 %.
- **Cause probable :** le fichier consolidé réunit plusieurs jeux de données de data.gouv. Pour les identifiants concernés, la ressource, le jeu de données et l'organisation source diffèrent : le même point est déclaré par deux sources (observé sur les colonnes `datagouv_*`).
- **Traitement :** garder une seule ligne par `id_pdc_itinerance`, celle dont `date_maj` est la plus récente. Les lignes sans `date_maj` passent en dernier.
- **Impact :** sans ce traitement, tous les comptages de points de charge (Q1, Q2, Q4) seraient surévalués d'environ 8 %.

## ANO-03 : manquants déguisés

- **Colonnes :** `num_pdl`, `restriction_gabarit`
- **Description :** des valeurs qui signifient « inconnu » sont écrites comme de vraies valeurs : `inconnu`, `xx`, « Restriction de gabarit non précisée », `0`, `0000000000000`, valeurs blanches. Une partie de `num_pdl` est en notation scientifique (`E+13`), ce qui a détruit l'identifiant.
- **Ampleur :** `restriction_gabarit` : 81 478 lignes (52,7 %) vidées, en plus des valeurs déjà vides. `num_pdl` : 14 955 lignes (9,7 %) vidées, dont 7 543 valeurs bidon et 7 412 en notation scientifique (`E+13`), en plus des valeurs déjà vides.
- **Cause probable :** saisie libre sans contrôle côté déclarant, et passage par un tableur pour `num_pdl` (hypothèse non vérifiée).
- **Traitement :** remplacer ces valeurs par une valeur vide (`NaN`) dans `data/processed/`. Garder « Aucune Restriction » comme vraie valeur.
- **Impact :** les taux de manquants réels sont plus élevés que ceux du profil. Si Q5 utilise `restriction_gabarit`, elle doit le dire. Pas d'impact sur Q1 à Q4.

## ANO-04 : oui/non écrits de plusieurs façons

- **Colonnes :** `paiement_cb`, `gratuit`, `cable_t2_attache`
- **Description :** la même information est écrite `True`, `true`, `TRUE`, `False`, `false`, `FALSE`, `1` ou `0`, soit 8 valeurs distinctes au lieu de 2.
- **Ampleur :** `paiement_cb` : 7,5 % de vides (11 607 lignes), le reste réparti sur les 8 formes. `cable_t2_attache` : 48,4 % de vides (74 817 lignes).
- **Cause probable :** déclarations venant de sources différentes, sans format imposé (hypothèse non vérifiée).
- **Traitement :** normaliser en vrai booléen, sans tenir compte de la casse. `1` devient vrai et `0` faux (hypothèse à confirmer), les vides restent vides.
- **Impact :** Q5 (part des points payables par carte) serait faussée si on ne comptait qu'une seule forme de « vrai ».

## ANO-05 : code INSEE de la commune absent

- **Colonnes :** `code_insee_commune` (et `consolidated_commune`, `consolidated_code_postal`)
- **Description :** le code INSEE est vide pour une grande partie des points de charge, ce qui empêche de les rattacher à une commune et de leur associer une population.
- **Ampleur :** 69 218 lignes sur 154 545 après suppression des doublons (44,8 %).
- **Cause probable :** champ de géolocalisation consolidée non renseigné quand l'adresse n'a pas pu être rattachée à une commune (hypothèse non vérifiée).
- **Traitement :** conserver les lignes, ne pas inventer de commune. Exclure ces lignes des calculs par commune (Q1) et indiquer leur part dans les résultats. Récupérer la commune à partir des coordonnées ou du code postal est une piste à décider avec le groupe.
- **Impact :** Q1 (points de charge pour 10 000 habitants par commune) n'est calculée que sur environ 55 % des lignes. Les taux par commune sont sous-estimés.

## ANO-06 : code postal saisi à la place du code INSEE

- **Colonnes :** `code_insee_commune`
- **Description :** pour certaines lignes, la colonne du code INSEE contient un code postal (par exemple 33000, 67000, 86000, 77700), qui ne correspond à aucune commune du fichier INSEE.
- **Ampleur :** 7 290 lignes sur 154 545 (4,7 %), 738 codes différents. Dans le Calvados : 41 lignes sur 1 848 (2,2 %).
- **Cause probable :** confusion entre code postal et code INSEE à la saisie. Pour 92,1 % des lignes concernées, la valeur de `code_insee_commune` est identique à `consolidated_code_postal`.
- **Traitement :** conserver les lignes, sans population (la jointure les laisse vides). Pas de correction automatique : un code postal couvre souvent plusieurs communes. Retrouver la commune via les coordonnées est une piste à décider avec le groupe.
- **Impact :** ces points de charge sont exclus des calculs par commune (Q1). Au niveau du Calvados, l'effet est faible (2,2 %). Rare, mais possible : un code postal qui coïnciderait avec le vrai code INSEE d'une autre commune serait rattaché à tort.

## ANO-07 : puissance nominale à 0 kW

- **Colonne :** `puissance_nominale`
- **Description :** des points de charge déclarent une puissance de 0 kW, impossible pour une borne en service. Aucun mélange de watts et de kilowatts : aucune valeur entre 1 243 et 1 000 000.
- **Ampleur :** 11 596 points sur 154 545 en France (7,5 %), dont 2 dans le Calvados (fichier figé du 03/12/2026, après dédoublonnage). Par ailleurs, 350 points dépassent 400 kW en France (600 kW : 308 ; 1 242 kW : 4), aucun dans le Calvados.
- **Cause probable :** champ rempli par défaut quand la puissance est inconnue.
- **Traitement :** `corriger_puissances` (src/cleaning.py) crée la colonne `puissance_kw` (en kW), où toute puissance ≤ 0 devient vide. La colonne d'origine est conservée telle quelle. Les valeurs au-dessus de 400 kW sont conservées.
- **Impact :** Q2 utilise `puissance_kw` : les points à 0 kW ne sont classés dans aucune tranche, mais restent comptés dans les totaux (Q1, Q3, Q4, Q5).
## ANO-08 : réseau du SDEC Énergie daté de 2026

- **Colonnes :** `date_mise_en_service`, `nom_amenageur`
- **Description :** presque tous les points de charge dont l'aménageur est « Syndicat Départemental d'Energies du Calvados (SDEC ENERGIE) » ont une date de mise en service en 2026, surtout en janvier (683 points) et février (328). Leur `date_maj` est surtout au 19 et 20/10/2026. Le réseau du SDEC (Mobisdec) existe pourtant depuis plusieurs années.
- **Ampleur :** 1 111 des 1 117 points du SDEC (99,5 %), soit 1 111 des 1 147 mises en service de 2026 dans le Calvados (96,9 %) et 60 % des 1 848 points du département (fichier figé du 03/12/2026, après nettoyage).
- **Cause probable :** redéclaration de tout le réseau début 2026 (changement d'exploitant ou d'identifiants) : la date déclarée serait celle de la nouvelle déclaration, pas celle de l'installation. Hypothèse non vérifiée, question à poser au commanditaire.
- **Traitement :** signalé, dates conservées. 2026 est montrée à part dans Q3 (année incomplète, part du SDEC visible) et exclue de H2 (années complètes seulement). Contrôle de robustesse : H2 recalculée sans les points du SDEC (notebook, section 6).
- **Impact :** Q3 dans le Calvados : le pic de 2026 est artificiel, et les années 2016 à 2025 sont sous-estimées d'autant, car l'ancienneté réelle du réseau du SDEC est inconnue. H2 : résultat inchangé sans le SDEC (× 17,3 avec, × 17,1 sans). Q1, Q2, Q4 et Q5 ne sont pas touchées (elles ne lisent pas la date).
## ANO-09 : accents abîmés et espaces en trop dans les textes

- **Colonnes :** `condition_acces`, `implantation_station`, `horaires`
- **Description :** certains textes ont des accents abîmés : « Accčs libre » au lieu de « Accès libre », « Station dédiée ŕ la recharge rapide » au lieu de « à ». Certains horaires commencent par une espace (« 24/7 »).
- **Ampleur :** France : 10 159 lignes « Accčs libre » ou « AccŹs libre » (6,6 %) et 4 536 horaires avec une espace. Calvados : 135 lignes (7,3 %) et 88 horaires (fichier figé du 03/12/2026, après nettoyage).
- **Cause probable :** caractères mal convertis (problème d'encodage) chez certains producteurs de données.
- **Traitement :** conservé, pas de correction dans le fichier. `criteres_acces` (Q5) cherche seulement le mot « libre » et retire les espaces des horaires avant de comparer. Test : `test_criteres_acces_tolere_accents_abimes_et_espaces`.
- **Impact :** sans ce traitement, Q5 compterait à tort 135 points du Calvados comme non accessibles. Toute analyse qui filtre `implantation_station` doit aussi en tenir compte (« ŕ » au lieu de « à »).
## ANO-10 : coordonnées GPS hors du département

- **Colonnes :** `coordonneesXY`, `consolidated_longitude`, `consolidated_latitude`
- **Description :** des points rattachés à une commune du Calvados ont des coordonnées situées dans un autre département. Le point « Scauto Bayeux » (16 bd Sadi Carnot, 14400 Bayeux, commune 14047) est déclaré à Rezé (Loire-Atlantique) ; deux points « Rue de la Mairie 80, 14400 Guéron » (commune 14400) sont placés à Chasseneuil-du-Poitou (Vienne).
- **Ampleur :** 3 points sur 1 848 dans le Calvados (fichier figé du 03/12/2026, après nettoyage). Non mesuré en France.
- **Cause probable :** coordonnées mal saisies par l'aménageur (Rezé) ; adresse mal découpée (« 80 » collé au code postal « 14400 ») puis géolocalisée à tort lors de la consolidation (Guéron).
- **Traitement :** conservé, pas de correction dans le fichier. Ces points sont comptés partout (ils ont un code commune), mais exclus de la carte de Q2 (notebook, section 5.2), qui ne garde que les latitudes 48,7 à 49,5 et les longitudes -1,25 à 0,5.
- **Impact :** aucun sur les chiffres (Q1 à Q5 lisent le code commune, pas les coordonnées). Sans le filtre, la carte de Q2 s'étirerait jusqu'à la Vienne et le Calvados y serait illisible.

## ANO-11 : coordonnées nulles ou hors de la France métropolitaine

- **Colonnes :** `consolidated_latitude`, `consolidated_longitude`
- **Description :** aucune coordonnée n'est vide, mais certaines valent 0 (latitude ou longitude), et d'autres sont situées hors de la France métropolitaine (latitude hors de 41 à 52 ou longitude hors de -5,5 à 10). Aucune latitude et longitude inversées.
- **Ampleur :** 6 lignes avec une latitude ou une longitude à 0 ; 753 lignes sur 154 545 (0,5 %) hors métropole ; 153 792 lignes en métropole (fichier figé du 03/12/2026, après nettoyage).
- **Cause probable :** points d'outre-mer, dont les positions sont légitimes mais non distinguées ici des erreurs de saisie (hypothèse non vérifiée), et valeur 0 mise par défaut.
- **Traitement :** conservé, pas de correction. Ces points restent comptés partout. Ils sont exclus des cartes centrées sur un département.
- **Impact :** aucun sur Q1 à Q5, qui lisent le code commune et non les coordonnées. Une carte de la France entière doit tenir compte des points d'outre-mer.

## ANO-12 : stations dont les points de charge ont des positions différentes

- **Colonnes :** `id_station_itinerance`, `consolidated_latitude`, `consolidated_longitude`
- **Description :** une station regroupe plusieurs points de charge, mais pour certaines stations les points n'ont pas tous la même position.
- **Ampleur :** 51 693 stations pour 154 545 points de charge, soit 3,0 points par station en moyenne (médiane 2, maximum 505). 541 stations (1,0 %) ont plusieurs positions différentes.
- **Cause probable :** coordonnées saisies point par point avec des écarts, ou points de charge rattachés à une mauvaise station (hypothèse non vérifiée).
- **Traitement :** conservé. L'unité de comptage reste le point de charge (`id_pdc_itinerance`) ; ne jamais écrire « station » pour désigner un point de charge.
- **Impact :** un indicateur compté en stations est environ trois fois plus petit que le même compté en points de charge, donc l'unité doit toujours être écrite. Les positions multiples ne gênent que les cartes.
## ANO-13 : rupture de série : mises en service déclarées en lot, pics et mois vides

- **Colonnes :** `date_mise_en_service`
- **Description :** les mises en service par mois ne suivent pas une courbe régulière : 139 mois sans aucune mise en service sur 291 (d'octobre 2002 à décembre 2026) et des pics isolés : juin 2026 (4 673 points), mars 2023 (2 831), juin 2023 (1 945), juin 2024 (1 914), juillet 2023 (1 907).
- **Ampleur :** juin 2026 seul représente 5,5 % des 85 167 points datés (cf. ANO-01). Par année : 2021 : 8 997 ; 2022 : 12 221 ; 2023 : 18 204 ; 2024 : 15 368 ; 2025 : 10 966 ; 2026 : 12 387 (année incomplète, déjà au-dessus de 2025). Fichier figé du 03/12/2026, après nettoyage.
- **Cause probable :** changement de périmètre : un opérateur ou un syndicat déclare d'un coup tout un réseau avec une date unique (voir ANO-08 pour le SDEC), ce qui rend deux périodes non comparables. Pour juin 2026, aucune cause n'est établie (hypothèse non vérifiée). Les mois vides se concentrent sans doute sur les premières années, quand le parc était petit (hypothèse non vérifiée).
- **Traitement :** signalé, dates conservées, aucun lissage. 2026 est présentée à part dans Q3 (année incomplète).
- **Impact :** Q3 : la courbe par année mélange le rythme d'installation et les dates de déclaration. Une hausse ou une baisse d'une année à l'autre ne doit pas être lue comme un rythme de déploiement sans le préciser.

## ANO-14 : mises à jour concentrées sur quelques jours

- **Colonnes :** `date_maj`
- **Description :** la date de mise à jour est groupée sur très peu de jours : 02/12/2026 (19 767 lignes), 22/11 (15 374), 13/11 (13 986), 30/11 (10 283) et 12/11 (8 839).
- **Ampleur :** ces 5 jours couvrent 68 249 lignes sur 154 545 (44,2 %).
- **Cause probable :** mises à jour en lot par les producteurs de données (hypothèse non vérifiée).
- **Traitement :** conservé. `date_maj` sert uniquement à choisir la ligne la plus récente parmi les doublons (ANO-02).
- **Impact :** `date_maj` ne mesure pas l'ancienneté d'une borne et ne doit jamais servir à la dater. Q3 repose sur `date_mise_en_service`.

## ANO-15 : couverture géographique inégale

- **Colonnes :** `code_insee_commune`, `population`
- **Description :** seuls les points avec un code INSEE valide et une population peuvent être rattachés à une commune. La couverture par département est très inégale.
- **Ampleur :** 76 508 lignes sur 154 545 (49,5 %) sans code ou sans population (ANO-05 : 69 218 et ANO-06 : 7 290). Sur les autres lignes : 7 193 communes ou arrondissements avec au moins un point et 99 départements représentés (la France en compte 101). Les moins couverts : La Réunion (974) : 1 point ; Martinique (972) : 6 ; Haute-Loire (43) : 65 ; Lot (46) : 70 ; Meuse (55) : 86. Période couverte : d'octobre 2002 à décembre 2026, mais seulement 261 mises en service datées en 2015, contre 18 204 en 2023. Contrôle des zéros initiaux : les 85 327 codes INSEE renseignés ont tous 5 caractères, aucun zéro initial n'a été perdu. `consolidated_code_postal` est vide sur 82 997 lignes (53,7 %).
- **Cause probable :** codes INSEE absents ou invalides (ANO-05, ANO-06), et points d'outre-mer sans code commune exploitable (hypothèse non vérifiée).
- **Traitement :** signalé. Rien n'est exclu des totaux. Chaque résultat par commune ou par département doit indiquer la part de lignes non rattachées.
- **Impact :** Q1 par commune et toute comparaison entre départements sous-estiment les territoires dont les codes manquent. L'outre-mer ne peut pas être comparé. L'effet sur le Calvados est faible (ANO-06).
