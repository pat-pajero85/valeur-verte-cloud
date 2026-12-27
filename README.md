# Valeur verte dans le cloud : AWS S3 et BigQuery

Combien vaut le m² dans chaque commune des Pays de la Loire, et comment ce prix évolue-t-il ?

Ce projet reprend les ventes immobilières publiques (DVF, juillet 2021 à décembre 2025) de mon projet
[VALEUR_VERTE_PDL](https://github.com/pat-pajero85/VALEUR_VERTE_PDL), calculées avec pandas sur mon PC,
et les fait passer par une chaîne de traitement dans le cloud.

*Projet personnel de portfolio. Patrick MWANIA MAZEMBE, data analyst.*

## La chaîne

```
data.gouv.fr  ->  PC  ->  AWS S3  ->  BigQuery (tables brutes)  ->  BigQuery (SQL)  ->  contrôle
 25 fichiers             stockage     tout en texte                ventes nettoyées     avec le
 .csv.gz                 privé        1 table par fichier          prix médians         premier projet
```

| Étape | Fichier | Ce qu'il fait |
|---|---|---|
| 1 | `src/etape1_telecharger.py` | Télécharge 5 départements x 5 années |
| 2 | `src/etape2_s3.py` | Dépose les fichiers dans un bucket S3 privé, sans renvoyer ceux qui y sont déjà |
| 3 | `src/etape3_bigquery.py` | Lit S3 et charge une table brute par fichier |
| 4 | `src/etape4_sql.py` et `sql/` | Nettoie les ventes et calcule les prix médians en SQL |
| Contrôle | `src/controle.py` | Compare avec les résultats du premier projet |

## Résultats

- **1 317 534 lignes brutes** chargées dans BigQuery, dans 25 tables.
- **246 453 ventes** après nettoyage, soit exactement le même nombre que dans mon premier projet.
- **60 lignes de contrôle sur 60 identiques** : le SQL dans BigQuery retrouve les résultats calculés avec pandas.

Prix médian au m² entre 2022 et 2025 (`sql/04_evolution_2022_2025.sql`) :

| Territoire | Appartements 2022 → 2025 | Évolution | Maisons 2022 → 2025 | Évolution |
|---|---|---|---|---|
| Loire-Atlantique (44) | 3 672 € → 3 309 € | -9,9 % | 3 152 € → 2 871 € | -8,9 % |
| Maine-et-Loire (49) | 2 832 € → 2 791 € | -1,4 % | 2 064 € → 2 052 € | -0,6 % |
| Mayenne (53) | 1 877 € → 1 963 € | +4,6 % | 1 445 € → 1 509 € | +4,4 % |
| Sarthe (72) | 1 797 € → 1 859 € | +3,5 % | 1 605 € → 1 613 € | +0,5 % |
| Vendée (85) | 3 271 € → 3 319 € | +1,5 % | 2 391 € → 2 353 € | -1,6 % |
| Pays de la Loire | 3 229 € → 3 026 € | -6,3 % | 2 235 € → 2 195 € | -1,8 % |

La Loire-Atlantique, la plus chère au départ, est celle qui baisse le plus. La Mayenne progresse le plus,
pour les appartements comme pour les maisons.

## Choix techniques

- **Tables brutes en texte.** Les types sont convertis en SQL avec `SAFE_CAST` : une valeur illisible devient
  vide au lieu de bloquer le chargement.
- **Une table par fichier.** Je peux recharger un seul département sans toucher aux autres.
- **Droits minimaux.** L'utilisateur AWS du projet ne peut agir que sur le dossier `dvf/` de ce bucket
  (`aws/politique_iam.json`).
- **Pas de table partitionnée par date.** En mode gratuit, BigQuery efface les partitions au bout de 60 jours.
- **Données personnelles.** Seuls des résultats agrégés sont publiés. Une commune de moins de 10 ventes dans
  l'année n'apparaît pas.

## Lancer le projet

```bash
python -m venv mon_env
source mon_env/Scripts/activate      # Git Bash sous Windows
pip install -r requirements.txt
cp .env.example .env                 # puis remplir .env
python -m pytest -q
python -m src.etape1_telecharger
python -m src.etape2_s3
python -m src.etape3_bigquery
python -m src.etape4_sql
python -m src.controle
```

## Limites

- Ces prix sont des médianes brutes : une partie de l'évolution peut venir des types de biens vendus chaque année,
  et pas seulement des prix.
- La chaîne se lance à la main : elle n'est pas encore planifiée.
- Le mode gratuit de BigQuery refuse `INSERT`, `UPDATE` et `DELETE` : chaque table est recréée en entier.
- DVF est mis à jour par l'administration : un écart avec le premier projet peut venir de là.
