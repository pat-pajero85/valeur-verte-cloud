-- Prix médian au m² des maisons par commune et par année.
-- Une commune de moins de 10 ventes dans l'année n'est pas publiée (secret et fiabilité).
CREATE OR REPLACE TABLE `{jeu}.prix_commune_annee` AS

WITH medianes AS (
  SELECT
    code_commune, nom_commune, code_departement, annee,
    PERCENTILE_CONT(prix_m2, 0.5) OVER (PARTITION BY code_commune, annee) AS mediane
  FROM `{jeu}.dvf_ventes`
  WHERE type_bien = 'Maison'
)

SELECT
  code_commune,
  ANY_VALUE(nom_commune) AS nom_commune,
  ANY_VALUE(code_departement) AS code_departement,
  annee,
  COUNT(*) AS n_ventes,
  ROUND(ANY_VALUE(mediane)) AS prix_m2_median
FROM medianes
GROUP BY code_commune, annee
HAVING COUNT(*) >= 10
