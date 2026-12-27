"""Étape 4 : exécuter les requêtes du dossier sql/, dans l'ordre de leur numéro.

Usage : python -m src.etape4_sql
"""
from google.cloud import bigquery

from src import config
from src.etape3_bigquery import client_bq


def lire_sql(chemin) -> str:
    """Remplace {jeu} par projet.dataset dans le fichier SQL."""
    return chemin.read_text(encoding="utf-8").replace(
        "{jeu}", f"{config.GCP_PROJET}.{config.BQ_DATASET}")


def main():
    bq = client_bq()
    for chemin in sorted(config.SQL.glob("*.sql")):
        travail = bq.query(lire_sql(chemin))
        travail.result()
        print(f"{chemin.name} : terminé, {(travail.total_bytes_processed or 0) / 1e6:.0f} Mo lus")


if __name__ == "__main__":
    main()
