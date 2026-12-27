"""Étape 1 : télécharger les 25 fichiers DVF publics sur mon PC.

Usage : python -m src.etape1_telecharger
"""
import requests

from src import config


def main():
    config.DATA.mkdir(exist_ok=True)
    total = 0
    for annee, dep, nom in config.fichiers():
        chemin = config.DATA / nom
        if not chemin.exists():
            reponse = requests.get(config.URL_DVF.format(annee=annee, dep=dep), timeout=120)
            reponse.raise_for_status()
            chemin.write_bytes(reponse.content)
        total += chemin.stat().st_size
        print(f"{nom} : {chemin.stat().st_size / 1e6:.1f} Mo")
    print(f"Total : {len(config.fichiers())} fichiers, {total / 1e6:.1f} Mo")


if __name__ == "__main__":
    main()
