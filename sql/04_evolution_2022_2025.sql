CREATE OR REPLACE TABLE `{jeu}.evolution_2022_2025` AS
SELECT
  code_departement,
  type_bien,
  MAX(IF(annee = 2022, prix_m2_median, NULL)) AS prix_2022,
  MAX(IF(annee = 2025, prix_m2_median, NULL)) AS prix_2025,
  ROUND(100 * (
    SAFE_DIVIDE(
      MAX(IF(annee = 2025, prix_m2_median, NULL)),
      MAX(IF(annee = 2022, prix_m2_median, NULL))
    ) - 1
  ), 1) AS evolution_pct
FROM `{jeu}.prix_departement_annee`
GROUP BY code_departement, type_bien
ORDER BY evolution_pct