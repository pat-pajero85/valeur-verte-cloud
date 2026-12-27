"""Contrôle : les résultats BigQuery retrouvent-ils ceux du projet VALEUR_VERTE_PDL ?

Le fichier de référence vient du premier projet, calculé avec pandas. Un écart peut aussi
venir d'une mise à jour des fichiers DVF depuis la première collecte.

Usage : python -m src.controle
"""
import pandas as pd

from src import config
from src.etape3_bigquery import client_bq

CLES = ["code_departement", "type_bien", "annee"]


def comparer(obtenu: pd.DataFrame, attendu: pd.DataFrame) -> pd.DataFrame:
    c = attendu[CLES + ["n_ventes", "prix_m2_median"]].merge(
        obtenu[CLES + ["n_ventes", "prix_m2_median"]],
        on=CLES, how="outer", suffixes=("_attendu", "_obtenu"))
    c["ecart_ventes"] = c.n_ventes_obtenu - c.n_ventes_attendu
    c["ecart_prix"] = c.prix_m2_median_obtenu - c.prix_m2_median_attendu
    return c


def main():
    lignes = client_bq().query(
        f"SELECT * FROM `{config.GCP_PROJET}.{config.BQ_DATASET}.prix_departement_annee`").result()
    obtenu = pd.DataFrame([dict(ligne) for ligne in lignes])
    attendu = pd.read_csv(config.REFERENCE, sep=";", decimal=",", encoding="utf-8-sig",
                          dtype={"code_departement": str})
    c = comparer(obtenu, attendu)
    region = c[c.code_departement == "Total"]
    print(f"Ventes : {region.n_ventes_obtenu.sum():,.0f} dans BigQuery, "
          f"{region.n_ventes_attendu.sum():,.0f} dans le premier projet")
    differents = c[(c.ecart_ventes != 0) | (c.ecart_prix.abs() > 1) | c.ecart_prix.isna()]
    print(f"{len(c) - len(differents)} lignes identiques sur {len(c)}")
    if len(differents):
        print(differents.to_string(index=False))


if __name__ == "__main__":
    main()
