# -*- coding: utf-8 -*-
"""Lecture de config.json, commune à tous les scripts.

Chaque script prend en argument facultatif le dossier de l'arbre (celui qui contient
arbre.ged, documents/, lieux-coords.json…) ; par défaut, le dossier du dépôt.
    python generer-vue.py            # arbre.ged à la racine du dépôt
    python generer-vue.py exemple    # arbre d'exemple fourni avec le dépôt

La configuration est cherchée dans <dossier>/config.json, puis dans config.json à la racine
du dépôt. Sans fichier, les valeurs par défaut ci-dessous s'appliquent : racine I1 et
quartiers déduits des quatre grands-parents de la racine.
"""
import json
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent

# Couleurs des quatre quartiers (mode clair, mode sombre), dans l'ordre :
# père du père, mère du père, père de la mère, mère de la mère.
COULEURS = [("#3d5a80", "#7fa3d1"), ("#5d8150", "#8fbb7e"), ("#b0603b", "#e08d66"), ("#7c4a7c", "#bf8fbf")]
ROLES = ["Grand-père paternel", "Grand-mère paternelle", "Grand-père maternel", "Grand-mère maternelle"]

DEFAUTS = {
    "titre": "Arbre de famille",
    "titre_almanach": "Almanach de la famille",
    "nom_famille": "",
    "racine": "I1",
    # Liste de 4 quartiers au plus : {"cle", "grand_parent", "nom", "court", "couleur", "couleur_sombre"}.
    # Champs omis : déduits de l'arbre (grand-parent de la racine, son nom de famille, couleurs par défaut).
    "quartiers": [],
    # Lieux hors de France ou introuvables par geo.api.gouv.fr : {"Nom de la commune": [longitude, latitude]}
    "lieux_manuels": {},
    # Lien « archives » affiché pour chaque lieu de vie : {"libelle": "...", "url": "https://...{lieu}..."} ou null
    "recherche_archives": None,
    # Lien vers un récit familial affiché dans l'en-tête de l'arbre : {"libelle": "...", "url": "recits/....html"} ou null
    "lien_recit": None,
    # Liens externes de la fiche personne. Variables remplacées (encodées) : {nom}, {prenom}, {lieu}, {arbre}.
    # null ou false : le lien n'est pas affiché. Seules les URL http(s) sont acceptées par la page.
    "liens_externes": {
        "recherche_individu": "https://www.geneanet.org/fonds/individus/?go=1&nom={nom}&prenom={prenom}",
        "cartes_postales": "https://www.geneanet.org/cartes-postales/search?q={lieu}",
        "arbre_membre": "https://gw.geneanet.org/{arbre}?lang=fr&n={nom}&p={prenom}",
    },
    "export": {
        "seuil_naissance": 1926,   # personnes nées (ou estimées nées) cette année ou après : retirées
        "seuil_notes": 1870,       # notes retirées pour les personnes nées cette année ou après
        "seuil_adresses": 1850,    # domiciles et adresses retirés pour les personnes nées cette année ou après
        "mots_prives": [],         # mots qui font retirer une note (prénoms de personnes vivantes…)
    },
}

RESERVES = {"souche", "autre", "papier", "papier2", "carte", "encre", "encre2", "trait", "or", "serif", "sans",
            "lueur", "ombre", "homme", "femme"}


def charger(argv=None):
    """Renvoie (dossier de l'arbre, configuration complétée par les valeurs par défaut)."""
    argv = sys.argv[1:] if argv is None else argv
    dossier = Path(argv[0]).resolve() if argv else ICI
    if not dossier.is_dir():
        sys.exit(f"Dossier introuvable : {dossier}")
    cfg = json.loads(json.dumps(DEFAUTS))
    for f in (dossier / "config.json", ICI / "config.json"):
        if f.exists():
            lu = json.loads(f.read_text(encoding="utf-8"))
            exp = {**cfg["export"], **(lu.get("export") or {})}
            le = lu.get("liens_externes", {})
            # « liens_externes »: null ou false masque tous les liens ; sinon fusion clé par clé avec les défauts
            liens = {k: None for k in cfg["liens_externes"]} if le in (None, False) else {**cfg["liens_externes"], **le}
            cfg.update(lu)
            cfg["export"] = exp
            cfg["liens_externes"] = liens
            break
    for q in cfg["quartiers"]:
        if q.get("cle") and (not re.match(r"^[a-z][a-z0-9_-]*$", q["cle"]) or q["cle"] in RESERVES):
            sys.exit(f"config.json : clé de quartier invalide « {q['cle']} » (minuscules, chiffres, - ou _ ; "
                     f"pas {', '.join(sorted(RESERVES))})")
    return dossier, cfg


def quartiers(cfg, grands_parents, nom_de):
    """Complète la liste des quartiers.

    grands_parents : les 4 grands-parents de la racine déduits de l'arbre (None si inconnu),
    dans l'ordre père du père, mère du père, père de la mère, mère de la mère.
    nom_de : fonction identifiant -> nom de famille (ou "").
    """
    donnes = cfg.get("quartiers") or [{} for _ in range(4)]
    out = []
    for i, q in enumerate(donnes[:4]):
        gp = q.get("grand_parent") or (grands_parents[i] if i < len(grands_parents) else None)
        if not gp:
            continue
        nom = nom_de(gp) or ROLES[i]
        clair, sombre = COULEURS[i % 4]
        out.append({
            "cle": q.get("cle") or f"q{i + 1}",
            "gp": gp,
            "nom": q.get("nom") or nom,
            "court": q.get("court") or nom,
            "couleur": q.get("couleur") or clair,
            "couleur_sombre": q.get("couleur_sombre") or q.get("couleur") or sombre,
        })
    return out
