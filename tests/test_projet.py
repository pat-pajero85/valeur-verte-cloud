"""Tests sans compte cloud : aucune connexion à AWS ni à Google Cloud."""
import gzip

import pandas as pd

from src import config
from src.controle import comparer
from src.etape2_s3 import envoyer, vider
from src.etape3_bigquery import nom_table, schema_texte
from src.etape4_sql import lire_sql


class FauxS3:
    """Imite les trois appels S3 utilisés par le projet."""

    def __init__(self):
        self.objets = {}

    def list_objects_v2(self, Bucket, Prefix):
        return {"Contents": [{"Key": k, "Size": v} for k, v in self.objets.items()
                             if k.startswith(Prefix)]}

    def upload_file(self, chemin, bucket, cle):
        self.objets[cle] = len(open(chemin, "rb").read())

    def delete_object(self, Bucket, Key):
        del self.objets[Key]


def test_25_fichiers():
    noms = [nom for _, _, nom in config.fichiers()]
    assert len(set(noms)) == 25
    assert "2023_53.csv.gz" in noms


def test_envoi_s3_sans_doublon(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA", tmp_path)
    for _, _, nom in config.fichiers():
        (tmp_path / nom).write_bytes(b"contenu")
    s3 = FauxS3()
    assert envoyer(s3) == 25
    assert envoyer(s3) == 0          # deuxième passage : rien à renvoyer
    assert vider(s3) == 25
    assert s3.objets == {}


def test_schema_tout_en_texte():
    contenu = gzip.compress("id_mutation,valeur_fonciere\n2023-1,170000\n".encode())
    schema = schema_texte(contenu)
    assert [(c.name, c.field_type) for c in schema] == [
        ("id_mutation", "STRING"), ("valeur_fonciere", "STRING")]


def test_nom_table():
    assert nom_table(2023, "53") == "dvf_brut_2023_53"


def test_sql_sans_marqueur_restant():
    fichiers = sorted(config.SQL.glob("*.sql"))
    assert len(fichiers) >= 3
    for f in fichiers:
        assert "{jeu}" not in lire_sql(f)


def test_controle_repere_un_ecart():
    attendu = pd.DataFrame({"code_departement": ["53", "72"], "type_bien": "Maison",
                            "annee": 2023, "n_ventes": [100, 200],
                            "prix_m2_median": [1500.0, 1600.0]})
    obtenu = attendu.assign(n_ventes=[100, 190])
    c = comparer(obtenu, attendu)
    assert list(c.ecart_ventes) == [0, -10]
