"""Téléchargement des données sources (fichier IRVE consolidé, populations INSEE).

Usage : python -m src.download
"""

import csv
import hashlib
import zipfile
from datetime import datetime
from pathlib import Path

import requests

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_BRUT = RACINE / "data" / "raw"
JOURNAL = DOSSIER_BRUT / "sources.csv"

SOURCES = {
    # Version figée : consolidation data.gouv.fr du 2026-12-03 (décision du 2026-12-03).
    # data.gouv.fr ne garde que la consolidation du jour : la version figée du
    # 2026-11-12 a disparu (erreur 404). On télécharge donc une copie hébergée dans
    # une Release du dépôt, qui ne bouge plus. Origine de la copie :
    # https://static.data.gouv.fr/resources/base-nationale-des-irve-data-gouv-
    # infrastructures-de-recharge-pour-vehicules-electriques-donnees-statiques/
    # 20261203-050447/consolidation-etalab-schema-irve-statique-v-2.3.1-20261203.csv
    "irve": {
        "url": (
            "https://github.com/nsgarsene-coder/projet1-IRVE/releases/download/"
            "donnees-irve-20261203/"
            "consolidation-etalab-schema-irve-statique-v-2.3.1-20261203.csv"
        ),
        "fichier": "irve_consolide.csv",
        # Empreinte publiée par data.gouv.fr : prouve que la copie est identique.
        "sha1": "bd7f48524030e08f795942287c5bcf0ea403c063",
    },
    # Populations de référence 2023, en vigueur au 1er janvier 2026.
    "insee": {
        "url": "https://api.insee.fr/melodi/file/DS_POPULATIONS_REFERENCE/DS_POPULATIONS_REFERENCE_2023_CSV_FR",
        "fichier": "insee_populations_2023.zip",
    },
}


def telecharger(url: str, destination: Path | str, timeout: int = 60) -> Path:
    """Télécharge url dans destination et renvoie le chemin du fichier écrit."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    # On écrit d'abord dans un .part : un téléchargement coupé ne doit pas laisser
    # un fichier incomplet qui ressemblerait à un fichier valide.
    partiel = destination.with_name(destination.name + ".part")
    try:
        with requests.get(url, stream=True, timeout=timeout) as reponse:
            reponse.raise_for_status()
            with partiel.open("wb") as f:
                for bloc in reponse.iter_content(chunk_size=1 << 20):
                    f.write(bloc)
    except BaseException:
        partiel.unlink(missing_ok=True)
        raise
    partiel.replace(destination)
    return destination


def verifier_sha1(chemin: Path | str, attendu: str) -> None:
    """Lève ValueError si l'empreinte SHA-1 du fichier n'est pas celle attendue."""
    empreinte = hashlib.sha1()
    with Path(chemin).open("rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            empreinte.update(bloc)
    if empreinte.hexdigest() != attendu.lower():
        raise ValueError(
            f"{Path(chemin).name} : SHA-1 {empreinte.hexdigest()} au lieu de {attendu}"
        )


def extraire_zip(archive: Path | str, dossier: Path | str) -> list[str]:
    """Extrait l'archive dans dossier et renvoie la liste des fichiers extraits."""
    with zipfile.ZipFile(archive) as zf:
        zf.extractall(dossier)
        return zf.namelist()


def noter_source(
    nom: str, url: str, chemin: Path | str, journal: Path | str = JOURNAL
) -> None:
    """Ajoute au journal la source, son URL, la date et la taille du fichier."""
    chemin, journal = Path(chemin), Path(journal)
    nouveau = not journal.exists() or journal.stat().st_size == 0
    with journal.open("a", newline="", encoding="utf-8") as f:
        ecrivain = csv.writer(f)
        if nouveau:
            ecrivain.writerow(["source", "url", "fichier", "date", "octets"])
        ecrivain.writerow(
            [
                nom,
                url,
                chemin.name,
                datetime.now().isoformat(timespec="seconds"),
                chemin.stat().st_size,
            ]
        )


def main() -> None:
    for nom, source in SOURCES.items():
        chemin = telecharger(source["url"], DOSSIER_BRUT / source["fichier"])
        if "sha1" in source:
            # Un autre fichier donnerait d'autres chiffres sans que personne le voie :
            # on le supprime pour que le nettoyage ne puisse pas le lire.
            try:
                verifier_sha1(chemin, source["sha1"])
            except ValueError:
                chemin.unlink()
                raise
        noter_source(nom, source["url"], chemin)
        print(f"{nom} : {chemin.relative_to(RACINE)} ({chemin.stat().st_size} octets)")
        if zipfile.is_zipfile(chemin):
            print(f"  extrait : {', '.join(extraire_zip(chemin, DOSSIER_BRUT))}")


if __name__ == "__main__":
    main()
