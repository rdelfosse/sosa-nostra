# -*- coding: utf-8 -*-
"""Génère carte.html : carte des lieux de vie des ancêtres directs, avec une frise
qui fait apparaître les générations et les déplacements parents → enfants.

Usage : python generer-carte.py [dossier]
Les coordonnées des communes sont mises en cache dans <dossier>/lieux-coords.json
(géocodage par geo.api.gouv.fr, à partir du nom de la commune et du numéro de département).
Hors ligne, seul le cache est utilisé : les lieux absents du cache ne sont pas placés.
Lieux hors de France ou introuvables : « lieux_manuels » dans config.json.
Format attendu des lieux (PLAC) : « Commune, 59, Nord, France » ou « Commune, Province, Pays ».
"""
import importlib.util
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

ICI = Path(__file__).resolve().parent
SORTIE = ICI / "carte.html"
CACHE = ICI / "lieux-coords.json"

spec = importlib.util.spec_from_file_location("vue", ICI / "generer-vue.py")
vue = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vue)

# Lieux hors de France (ou que l'API ne trouve pas) : [longitude, latitude], complétés par config.json
MANUELS = {}


def commune(plac):
    """« Commune, 59, Nord, France » -> ("Commune", "59", "France") ; None si inexploitable."""
    if not plac or plac.startswith("{"):
        return None
    parts = [x.strip() for x in plac.split(",")]
    nom = re.sub(r"\s*\(.*?\)", "", parts[0]).strip()
    nom = re.sub(r"^\d+.*?,", "", nom).strip()
    if re.match(r"^\d", nom) and len(parts) > 1:  # adresse : « 27 rue …, Commune, … »
        nom, parts = parts[1], parts[1:]
    dep = parts[1] if len(parts) > 1 and re.match(r"^\d{2}$", parts[1]) else None
    pays = parts[-1] if len(parts) > 1 else "France"
    return nom, dep, pays


def geocoder(lieux):
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    for plac in sorted(lieux):
        c = commune(plac)
        if not c:
            continue
        nom, dep, pays = c
        cle = f"{nom}|{dep or pays}"
        if cle in cache:
            continue
        if nom in MANUELS:
            cache[cle] = MANUELS[nom]
            continue
        if pays != "France" or not dep:
            print(f"  ? lieu non géocodé : {plac}")
            continue
        q = urllib.parse.urlencode({"nom": nom, "codeDepartement": dep, "fields": "centre", "limit": 1})
        try:
            with urllib.request.urlopen(f"https://geo.api.gouv.fr/communes?{q}", timeout=20) as r:
                res = json.loads(r.read().decode("utf-8"))
            if res:
                cache[cle] = res[0]["centre"]["coordinates"]
            else:
                print(f"  ? commune introuvable : {plac}")
        except Exception as e:  # réseau indisponible : on garde le cache
            print(f"  ! géocodage impossible pour {plac} : {e}")
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    return cache


def coord(cache, plac):
    c = commune(plac)
    if not c:
        return None
    nom, dep, pays = c
    return cache.get(f"{nom}|{dep or pays}")


def main():
    global SORTIE, CACHE
    cfg = vue.preparer()
    SORTIE = vue.DOSSIER / "carte.html"
    CACHE = vue.DOSSIER / "lieux-coords.json"
    MANUELS.update(cfg.get("lieux_manuels") or {})
    P, F, S = vue.extraire()
    racine = cfg["racine"]
    if racine not in P:
        raise SystemExit(f"config.json : la racine « {racine} » n'existe pas dans {vue.GED.name}")
    quarts = vue.quartiers(P, F, cfg, racine)
    gps = {q["cle"]: q["gp"] for q in quarts}
    lig = vue.lignees(P, F, racine, gps)

    # numérotation Sosa des ancêtres directs
    sosa = {racine: 1}
    file = [racine]
    while file:
        x = file.pop(0)
        for fc in P[x]["famc"][:1]:
            f = F.get(fc["f"])
            if not f:
                continue
            for y, n in ((f["husb"], 2 * sosa[x]), (f["wife"], 2 * sosa[x] + 1)):
                if y and y not in sosa:
                    sosa[y] = n
                    file.append(y)

    def mariage(pid):
        for fid in P[pid]["fams"]:
            f = F.get(fid)
            if f:
                for e in f["evts"]:
                    if e["type"] == "Mariage":
                        return e
        return None

    lieux = set()
    for pid in sosa:
        p = P[pid]
        for e in (p["birt"], p["deat"], mariage(pid)):
            if e and e["lieu"]:
                lieux.add(e["lieu"])
    cache = geocoder(lieux)

    gens = []
    for pid, n in sosa.items():
        p = P[pid]
        g = n.bit_length()  # 1 = racine
        vivant = p["prive"] or (not p["deat"] and (p["birt"] or {}).get("an") and p["birt"]["an"] > 1925) \
            or (not p["deat"] and not p["birt"] and g <= 3)
        ev = {}
        for cle, e in (("n", p["birt"]), ("m", mariage(pid)), ("d", p["deat"])):
            if e:
                ev[cle] = {"an": e["an"], "date": e["date"], "lieu": e["lieuc"],
                           "xy": coord(cache, e["lieu"]) if e["lieu"] else None}
        gens.append({
            "id": pid, "sosa": n, "g": g, "lig": lig.get(pid, "souche"), "sex": p["sex"],
            "nom": "Personne vivante" if vivant else f'{p["given"]} {p["surname"]}'.strip(),
            "vivant": bool(vivant), "ev": ev,
        })

    # année de référence de chaque ancêtre (naissance, sinon estimée)
    par_sosa = {x["sosa"]: x for x in gens}

    def an_ref(x, vu=0):
        e = x["ev"]
        if e.get("n", {}).get("an"):
            return e["n"]["an"]
        if e.get("m", {}).get("an"):
            return e["m"]["an"] - 25
        if e.get("d", {}).get("an"):
            return max(e["d"]["an"] - 60, 1600)
        enf = par_sosa.get(x["sosa"] // 2)
        if enf and vu < 5:
            return an_ref(enf, vu + 1) - 28
        return None

    for x in gens:
        x["an"] = an_ref(x)
        # lieu principal : naissance, sinon mariage, sinon décès
        for cle in ("n", "m", "d"):
            if x["ev"].get(cle, {}).get("xy"):
                x["xy"] = x["ev"][cle]["xy"]
                x["xyk"] = cle
                break
        else:
            x["xy"] = None

    data = {"A": sorted(gens, key=lambda x: x["sosa"]),
            "noms": {**{q["cle"]: q["nom"] for q in quarts}, "souche": "Famille proche"},
            "config": vue.config_page(cfg, quarts)}
    gab = (ICI / "vue" / "carte-gabarit.html").read_text(encoding="utf-8")
    SORTIE.write_text(gab.replace("/*__DONNEES__*/null", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")),
                      encoding="utf-8")
    places = sum(1 for x in gens if x["xy"])
    print(f"{SORTIE.name} : {len(gens)} ancêtres directs, {places} placés sur la carte, "
          f"{max(x['g'] for x in gens)} générations")


if __name__ == "__main__":
    main()
