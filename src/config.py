"""Paramètres du projet. Les noms propres à mes comptes sont lus dans le fichier .env."""
import os
from pathlib import Path

from dotenv import load_dotenv

RACINE = Path(__file__).resolve().parent.parent
load_dotenv(RACINE / ".env")

DATA = RACINE / "data"
SQL = RACINE / "sql"
REFERENCE = RACINE / "reference" / "prix_annee_attendu.csv"

# Même périmètre que le projet VALEUR_VERTE_PDL
DEPARTEMENTS = ["44", "49", "53", "72", "85"]
ANNEES = [2021, 2022, 2023, 2024, 2025]
URL_DVF = "https://files.data.gouv.fr/geo-dvf/latest/csv/{annee}/departements/{dep}.csv.gz"

AWS_PROFILE = os.getenv("AWS_PROFILE")
AWS_REGION = os.getenv("AWS_REGION", "eu-west-3")
S3_BUCKET = os.getenv("S3_BUCKET", "")
S3_PREFIXE = "dvf/brut/"

GCP_PROJET = os.getenv("GCP_PROJET", "")
BQ_DATASET = os.getenv("BQ_DATASET", "valeur_verte")
BQ_REGION = os.getenv("BQ_REGION", "EU")
PREFIXE_BRUT = "dvf_brut_"


def fichiers():
    """Les 25 fichiers du projet : (année, département, nom du fichier)."""
    return [(a, d, f"{a}_{d}.csv.gz") for a in ANNEES for d in DEPARTEMENTS]
