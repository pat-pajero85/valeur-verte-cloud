-- Prix médian au m² par département, type de bien et année, plus la région (« Total »).
-- Cette table sert au contrôle avec le premier projet.
CREATE OR REPLACE TABLE `{jeu}.prix_departement_annee` AS

WITH ventes AS (
  SELECT code_departement, type_bien, annee, prix_m2 FROM `{jeu}.dvf_ventes`
  UNION ALL
  SELECT 'Total' AS code_departement, type_bien, annee, prix_m2 FROM `{jeu}.dvf_ventes`
),

medianes AS (
  SELECT
    *,
    PERCENTILE_CONT(prix_m2, 0.5)
      OVER (PARTITION BY code_departement, type_bien, annee) AS mediane
  FROM ventes
)

SELECT
  code_departement, type_bien, annee,
  COUNT(*) AS n_ventes,
  ROUND(ANY_VALUE(mediane)) AS prix_m2_median
FROM medianes
GROUP BY code_departement, type_bien, annee
