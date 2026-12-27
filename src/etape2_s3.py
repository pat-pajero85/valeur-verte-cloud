"""Étape 2 : déposer les fichiers dans AWS S3.

Usage : python -m src.etape2_s3             envoie les fichiers absents du bucket
        python -m src.etape2_s3 --vider     supprime les fichiers du projet (séance 6)
"""
import sys

import boto3

from src import config


def client_s3():
    session = boto3.Session(profile_name=config.AWS_PROFILE, region_name=config.AWS_REGION)
    return session.client("s3")


def deja_dans_s3(s3) -> dict:
    """Fichiers du projet présents dans le bucket : {clé: taille en octets}."""
    reponse = s3.list_objects_v2(Bucket=config.S3_BUCKET, Prefix=config.S3_PREFIXE)
    return {o["Key"]: o["Size"] for o in reponse.get("Contents", [])}


def envoyer(s3) -> int:
    presents = deja_dans_s3(s3)
    envoyes = 0
    for _, _, nom in config.fichiers():
        chemin, cle = config.DATA / nom, config.S3_PREFIXE + nom
        if presents.get(cle) == chemin.stat().st_size:
            print(f"{nom} : déjà dans S3")
            continue
        s3.upload_file(str(chemin), config.S3_BUCKET, cle)
        envoyes += 1
        print(f"{nom} : envoyé")
    return envoyes


def vider(s3) -> int:
    cles = list(deja_dans_s3(s3))
    for cle in cles:
        s3.delete_object(Bucket=config.S3_BUCKET, Key=cle)
    return len(cles)


def main():
    s3 = client_s3()
    if "--vider" in sys.argv:
        print(f"{vider(s3)} fichiers supprimés de s3://{config.S3_BUCKET}")
        return
    print(f"{envoyer(s3)} fichiers envoyés dans s3://{config.S3_BUCKET}/{config.S3_PREFIXE}")


if __name__ == "__main__":
    main()
