# Ciblage des donateurs pour une campagne de fin d'année

> [!IMPORTANT]
> **Projet de démonstration de compétences, avec des données entièrement fictives.**
>
> - Ce dépôt a été réalisé par **Oumaima Hannoun** dans le cadre d'une candidature, uniquement pour montrer une méthode de travail : segmentation, ciblage, requêtes SQL et tableau de bord.
> - Toutes les données sont générées au hasard par `src/generer_donnees.py`. Les noms, les dons, les campagnes et les comportements sont inventés et ne correspondent à aucune personne réelle.
> - Les chiffres produits ne décrivent pas Apprentis d'Auteuil ni ses donateurs. Seuls les chiffres cités avec leur source dans la proposition jointe à la candidature sont publics.
> - Ce dépôt n'est ni affilié à Apprentis d'Auteuil, ni relu, ni validé par la fondation.

Démonstrateur préparé pour une candidature au poste de chargée de projets Data et CRM à la Direction Marketing et Études d'Apprentis d'Auteuil.

Le dépôt accompagne la proposition « Décembre, donateur par donateur ». Il montre la méthode de bout en bout :

1. une base donateurs fictive : 12 144 fiches, 68 419 dons de 2016 à 2026, 62 campagnes et 264 113 envois ;
2. une segmentation RFM (récence, fréquence, montant) en huit segments ;
3. le ciblage d'une campagne de fin d'année : canal, message, trois montants demandés par donateur, groupe témoin et test A/B ;
4. la mesure de ce que le courrier rapporte vraiment, grâce au groupe témoin de l'année précédente ;
5. des contrôles de qualité avant chaque extraction ;
6. une maquette de tableau de bord en trois pages, construite comme un rapport Power BI.

![Page « Vue d'ensemble » du tableau de bord](docs/tableau-de-bord-1.png)

## Lancer le démonstrateur

Il faut Python 3.10 ou plus récent et numpy. SQLite est inclus dans Python.

```bash
pip install -r requirements.txt
python src/generer_donnees.py      # crée data/*.csv et data/donateurs.db
python src/executer_requetes.py    # exécute sql/*.sql et écrit resultats/*.csv
python src/tableau_de_bord.py      # écrit tableau-de-bord/index.html
```

L'ensemble tourne en quelques secondes. La graine aléatoire est fixe : on retrouve les mêmes chiffres à chaque exécution.

## Contenu

| Dossier | Contenu |
|---|---|
| `data/` | Les tables en CSV : `donateurs`, `dons`, `campagnes`, `sollicitations` (qui a reçu quoi), `temoins` (groupe témoin). La base SQLite est recréée par le script et n'est pas versionnée. |
| `sql/` | Les requêtes, une par fichier, commentées en français. |
| `src/` | La génération des données, l'exécution des requêtes et la construction du tableau de bord. |
| `resultats/` | La sortie de chaque requête, en CSV. |
| `tableau-de-bord/` | La maquette du rapport, une page HTML autonome. |
| `docs/` | Les captures du tableau de bord. |

## Les requêtes

| Fichier | Ce qu'il fait |
|---|---|
| `00_schema.sql` | Crée les tables et les index. |
| `01_kpis_collecte.sql` | Collecte, donateurs actifs et part de décembre, année par année. |
| `02_vue_rfm.sql` | Vue `v_rfm` : notes de récence, de fréquence et de montant de chaque donateur au 30/11/2026. |
| `03_vue_segments.sql` | Vue `v_segments` : un segment par donateur, repérage des doublons et des emails invalides. |
| `04_segments_synthese.sql` | Poids de chaque segment en donateurs et en collecte. |
| `05_grille_rf.sql` | Grille récence × fréquence, base de la carte de chaleur. |
| `06_vue_ciblage_fa26.sql` | Vue `v_ciblage_fa26` : canal, groupe témoin, version A/B, trois montants demandés et code offre. |
| `07_plan_fa26.sql` | Volumes et coût d'envoi par segment et par canal. |
| `08_extraction_routeur.sql` | Le fichier pour l'imprimeur-routeur. |
| `09_performance_campagnes.sql` | Taux de réponse, collecte et rendement de chaque campagne. |
| `10_temoin_fa25.sql` | Courrier contre groupe témoin, décembre 2025. |
| `11_projection_fa26.sql` | Projection de la collecte de décembre à partir de l'effet mesuré en 2025. |
| `12_cohortes.sql` | Part des nouveaux donateurs qui redonnent les années suivantes. |
| `13_qualite.sql` | Huit contrôles à lancer avant chaque extraction. |
| `14_suivi_fin_annee.sql` | Collecte cumulée jour par jour depuis le 20 novembre, 2025 contre 2024. |
| `15_kpis_12_mois.sql` | Les chiffres du haut du tableau de bord. |
| `16_collecte_mensuelle.sql` | Collecte par mois et par type de don. |

## Ce que montre la base fictive

- 1,8 % des donateurs (les grands donateurs) apportent la moitié de la collecte des douze derniers mois.
- Face au groupe témoin, le courrier de décembre 2025 rapporte environ 20 € de plus par donateur dont le dernier don a moins d'un an, et presque rien au-delà de deux ans.
- Le plan proposé envoie 31 % de courriers de moins que l'année précédente et réserve le courrier aux donateurs sur qui il a un effet mesurable.

Ces résultats viennent de données simulées : ils illustrent la méthode et se recalent sur les vrais historiques de la fondation.

## Hypothèses

- Date d'arrêté de la base : 30 novembre 2026.
- Coûts unitaires : courrier 0,95 €, courrier court 0,60 €, email 0,01 €, appel 4 €.
- Réduction d'impôt affichée sur les bulletins : 75 % jusqu'à 1 000 € de dons, puis 66 % dans la limite de 20 % du revenu imposable.

## Voir le tableau de bord en ligne

Dans les réglages du dépôt, section **Pages**, choisir la branche `main` et le dossier `/ (root)`. La maquette est alors visible à l'adresse `https://oumaima-ha01.github.io/ciblage-donateurs-fin-annee/tableau-de-bord/`.
