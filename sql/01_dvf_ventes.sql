-- Une ligne par vente contenant exactement un logement.
-- Mêmes règles que filtrer_ventes() dans VALEUR_VERTE_PDL, réécrites en SQL.
CREATE OR REPLACE TABLE `{jeu}.dvf_ventes` AS

-- 1. Réunir les 25 tables brutes et convertir les types
WITH lignes AS (
  SELECT
    _TABLE_SUFFIX AS fichier,                    -- ex. 2023_53
    id_mutation,
    id_parcelle,
    SAFE_CAST(date_mutation AS DATE) AS date_mutation,
    code_departement,
    code_commune,
    nom_commune,
    type_local,
    SAFE_CAST(surface_reelle_bati AS FLOAT64) AS surface,
    SAFE_CAST(nombre_pieces_principales AS FLOAT64) AS pieces,
    SAFE_CAST(valeur_fonciere AS FLOAT64) AS prix
  FROM `{jeu}.dvf_brut_*`
  WHERE nature_mutation = 'Vente'
    AND type_local IN ('Maison', 'Appartement')
),

-- 2. Supprimer les doublons : un même logement peut apparaître sur plusieurs lignes
logements AS (
  SELECT
    fichier, id_mutation, id_parcelle, type_local, surface, pieces,
    ANY_VALUE(date_mutation) AS date_mutation,
    ANY_VALUE(code_departement) AS code_departement,
    ANY_VALUE(code_commune) AS code_commune,
    ANY_VALUE(nom_commune) AS nom_commune,
    ANY_VALUE(prix) AS prix
  FROM lignes
  WHERE date_mutation BETWEEN '2021-07-01' AND '2025-12-31'
  GROUP BY fichier, id_mutation, id_parcelle, type_local, surface, pieces
),

-- 3. Compter les logements de chaque vente
comptes AS (
  SELECT *, COUNT(*) OVER (PARTITION BY fichier, id_mutation) AS n_logements
  FROM logements
),

-- 4. Garder les ventes d'un seul logement et calculer le prix au m²
ventes_m2 AS (
  SELECT *, prix / surface AS prix_m2
  FROM comptes
  WHERE n_logements = 1 AND prix > 0 AND surface > 0
),

-- 5. Repérer les prix extrêmes, par fichier et type de bien
bornes AS (
  SELECT
    *,
    COUNT(*) OVER (PARTITION BY fichier, type_local) AS n_groupe,
    PERCENTILE_CONT(prix_m2, 0.01) OVER (PARTITION BY fichier, type_local) AS p01,
    PERCENTILE_CONT(prix_m2, 0.99) OVER (PARTITION BY fichier, type_local) AS p99
  FROM ventes_m2
  WHERE prix_m2 BETWEEN 200 AND 15000
)

SELECT
  id_mutation, date_mutation, EXTRACT(YEAR FROM date_mutation) AS annee,
  code_departement, code_commune, nom_commune,
  type_local AS type_bien, surface, pieces, prix, prix_m2
FROM bornes
WHERE n_groupe < 100 OR prix_m2 BETWEEN p01 AND p99
