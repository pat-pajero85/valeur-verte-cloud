"""Étape 3 : lire chaque fichier dans S3 et le charger tel quel dans BigQuery.

Une table brute par fichier (dvf_brut_2021_44, dvf_brut_2021_49...), toutes les colonnes
en texte : la conversion des types se fait ensuite en SQL, où elle est visible et testable.

Usage : python -m src.etape3_bigquery           charge les tables absentes
        python -m src.etape3_bigquery --tout    recharge tout (consomme le quota de stockage)
"""
import gzip
import io
import sys

from google.cloud import bigquery

from src import config
from src.etape2_s3 import client_s3


def client_bq():
    return bigquery.Client(project=config.GCP_PROJET, location=config.BQ_REGION)


def nom_table(annee: int, dep: str) -> str:
    return f"{config.PREFIXE_BRUT}{annee}_{dep}"


def schema_texte(contenu_gz: bytes) -> list:
    """Schéma lu dans la première ligne du CSV : toutes les colonnes en STRING."""
    with gzip.open(io.BytesIO(contenu_gz), "rt", encoding="utf-8-sig") as f:
        colonnes = f.readline().strip().split(",")
    return [bigquery.SchemaField(c, "STRING") for c in colonnes]


def charger(bq, contenu_gz: bytes, table: str) -> int:
    reglages = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.CSV,
        skip_leading_rows=1,
        schema=schema_texte(contenu_gz),
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
    )
    destination = f"{config.GCP_PROJET}.{config.BQ_DATASET}.{table}"
    bq.load_table_from_file(io.BytesIO(contenu_gz), destination, job_config=reglages).result()
    return bq.get_table(destination).num_rows


def main():
    s3, bq = client_s3(), client_bq()
    jeu = bigquery.Dataset(f"{config.GCP_PROJET}.{config.BQ_DATASET}")
    jeu.location = config.BQ_REGION
    bq.create_dataset(jeu, exists_ok=True)

    presentes = {t.table_id for t in bq.list_tables(jeu)}
    total = 0
    for annee, dep, nom in config.fichiers():
        table = nom_table(annee, dep)
        if table in presentes and "--tout" not in sys.argv:
            print(f"{table} : déjà chargée")
            continue
        objet = s3.get_object(Bucket=config.S3_BUCKET, Key=config.S3_PREFIXE + nom)
        lignes = charger(bq, objet["Body"].read(), table)
        total += lignes
        print(f"{table} : {lignes:,} lignes")
    print(f"Total chargé : {total:,} lignes")


if __name__ == "__main__":
    main()
