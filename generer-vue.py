# -*- coding: utf-8 -*-
"""Génère arbre.html (vue interactive) et statistiques.html (almanach) à partir de arbre.ged.

Usage : python generer-vue.py [dossier]
  dossier : celui qui contient arbre.ged (par défaut, le dossier du dépôt) ; ex. « exemple ».
À relancer après chaque modification de arbre.ged. Réglages (racine, titre, quartiers) : config.json.

Fichiers facultatifs, lus s'ils existent dans le dossier :
  - lieux.json        textes et images des lieux de vie (fiche personne) ;
  - lieux-coords.json coordonnées des communes (produit par generer-carte.py) ;
  - geneanet.json     tests, cousinages et pistes relevés sur Geneanet (voir fusionner_geneanet) ;
  - cousins.json      descendance des ancêtres relevée sur Geneanet (voir fusionner_cousins).
"""
import json
import re
from pathlib import Path

import configuration

ICI = Path(__file__).resolve().parent
DOSSIER = ICI
GED = DOSSIER / "arbre.ged"
SORTIE = DOSSIER / "arbre.html"
CFG = configuration.DEFAUTS


def preparer(argv=None):
    """Lit la ligne de commande et config.json ; fixe le dossier de l'arbre. Renvoie la configuration."""
    global DOSSIER, GED, SORTIE, CFG
    DOSSIER, CFG = configuration.charger(argv)
    GED = DOSSIER / "arbre.ged"
    SORTIE = DOSSIER / "arbre.html"
    if not GED.exists():
        raise SystemExit(f"Fichier introuvable : {GED}")
    return CFG


def quartiers(P, F, cfg, racine):
    """Les quartiers (lignées des quatre grands-parents de la racine), complétés depuis l'arbre."""
    def parents(pid):
        for fc in sorted(P.get(pid, {}).get("famc", []), key=lambda x: x.get("pedi") == "adopted"):
            f = F.get(fc["f"])
            if f:
                return f["husb"], f["wife"]
        return None, None
    gps = []
    for parent in parents(racine):
        gps += list(parents(parent)) if parent else [None, None]
    return configuration.quartiers(cfg, gps, lambda x: P[x]["surname"].title() if x in P else "")

MOIS = {"JAN": "janvier", "FEB": "février", "MAR": "mars", "APR": "avril", "MAY": "mai",
        "JUN": "juin", "JUL": "juillet", "AUG": "août", "SEP": "septembre", "OCT": "octobre",
        "NOV": "novembre", "DEC": "décembre"}


# ---------------------------------------------------------------- lecture GEDCOM
def lire(path):
    racine = {"tag": "ROOT", "val": "", "kids": []}
    pile = [(-1, racine)]
    for brut in path.read_text(encoding="utf-8-sig").splitlines():
        if not brut.strip():
            continue
        m = re.match(r"^(\d+)\s+(@[^@]+@\s+)?(\S+)\s?(.*)$", brut)
        if not m:
            continue
        niv, xref, tag, val = int(m.group(1)), (m.group(2) or "").strip(), m.group(3), m.group(4)
        while pile[-1][0] >= niv:
            pile.pop()
        parent = pile[-1][1]
        if tag == "CONC":
            parent["val"] += val
            continue
        if tag == "CONT":
            parent["val"] += "\n" + val
            continue
        noeud = {"tag": tag, "val": val, "xref": xref.strip("@"), "kids": []}
        parent["kids"].append(noeud)
        pile.append((niv, noeud))
    return racine["kids"]


def k(n, tag):
    return [c for c in n["kids"] if c["tag"] == tag]


def v(n, tag, defaut=""):
    l = k(n, tag)
    return l[0]["val"] if l else defaut


def ref(s):
    return s.strip("@")


# ---------------------------------------------------------------- dates
def date_fr(d):
    d = d.strip()
    if not d:
        return ""

    def simple(x):
        x = x.strip()
        p = x.split()
        if len(p) == 3 and p[1] in MOIS:
            j = "1er" if p[0] in ("1", "01") else str(int(p[0]))
            return f"{j} {MOIS[p[1]]} {p[2]}"
        if len(p) == 2 and p[0] in MOIS:
            return f"{MOIS[p[0]]} {p[1]}"
        return x

    m = re.match(r"^BET (.+) AND (.+)$", d)
    if m:
        return f"entre {simple(m.group(1))} et {simple(m.group(2))}"
    m = re.match(r"^FROM (.+) TO (.+)$", d)
    if m:
        return f"de {simple(m.group(1))} à {simple(m.group(2))}"
    for pre, mot in (("ABT ", "vers "), ("CAL ", "vers "), ("EST ", "vers "),
                     ("BEF ", "avant le "), ("AFT ", "après le "), ("FROM ", "à partir de ")):
        if d.startswith(pre):
            reste = simple(d[len(pre):])
            if mot.endswith("le ") and not reste[:1].isdigit():
                mot = mot.replace(" le ", " ")
            return mot + reste
    return simple(d)


def annee(d):
    m = re.search(r"(\d{4})", d or "")
    return int(m.group(1)) if m else None


def approx(d):
    return bool(re.match(r"^(ABT|CAL|EST|BEF|AFT|BET)", (d or "").strip()))


def lieu_court(p):
    if not p:
        return ""
    parts = [x.strip() for x in p.split(",")]
    ville = parts[0]
    if len(parts) >= 3 and parts[-1] == "France":
        return f"{ville} ({parts[2]})" if len(parts) > 2 else ville
    return ville


# ---------------------------------------------------------------- extraction
def citations(n):
    out = []
    for s in k(n, "SOUR"):
        out.append({"s": ref(s["val"]), "page": v(s, "PAGE"), "note": v(s, "NOTE")})
    return out


def objets(n):
    return [{"file": v(o, "FILE"), "titl": v(o, "TITL")} for o in k(n, "OBJE") if v(o, "FILE")]


def evenement(n, label=None):
    return {
        "type": label or n["tag"],
        "raw": v(n, "DATE"),
        "date": date_fr(v(n, "DATE")),
        "an": annee(v(n, "DATE")),
        "approx": approx(v(n, "DATE")),
        "lieu": v(n, "PLAC"),
        "lieuc": lieu_court(v(n, "PLAC")),
        "adr": v(n, "ADDR") + ((", " + v(k(n, "ADDR")[0], "CITY")) if k(n, "ADDR") and v(k(n, "ADDR")[0], "CITY") else ""),
        "cause": v(n, "CAUS"),
        "note": "\n".join(x["val"] for x in k(n, "NOTE")),
        "src": citations(n),
        "objs": objets(n),
    }


LIBELLES = {"BIRT": "Naissance", "DEAT": "Décès", "RESI": "Domicile", "MARR": "Mariage",
            "DIV": "Divorce", "ADOP": "Adoption", "BURI": "Inhumation", "BAPM": "Baptême"}


def extraire():
    recs = lire(GED)
    P, F, S = {}, {}, {}
    for r in recs:
        if r["tag"] == "INDI":
            noms = []
            for nm in k(r, "NAME"):
                brut = nm["val"]
                m = re.match(r"^(.*?)/(.*?)/", brut)
                given = v(nm, "GIVN", m.group(1).strip() if m else brut)
                surn = v(nm, "SURN", m.group(2).strip() if m else "")
                noms.append({"given": given, "surname": surn, "type": v(nm, "TYPE"),
                             "marnm": v(nm, "_MARNM")})
            principal = noms[0] if noms else {"given": "", "surname": ""}
            evts = []
            for t in ("RESI", "EVEN", "ADOP", "BURI", "BAPM"):
                for e in k(r, t):
                    lab = v(e, "TYPE") if t == "EVEN" else LIBELLES.get(t, t)
                    evts.append(evenement(e, lab))
            evts.sort(key=lambda e: e["an"] or 9999)
            P[r["xref"]] = {
                "id": r["xref"],
                "given": principal["given"],
                "surname": principal["surname"],
                "noms": noms,
                "sex": v(r, "SEX"),
                "birt": evenement(k(r, "BIRT")[0], "Naissance") if k(r, "BIRT") else None,
                "deat": evenement(k(r, "DEAT")[0], "Décès") if k(r, "DEAT") else None,
                "occu": [{"val": o["val"], "date": date_fr(v(o, "DATE"))} for o in k(r, "OCCU")],
                "evts": evts,
                "notes": [x["val"] for x in k(r, "NOTE")],
                "famc": [{"f": ref(f["val"]), "pedi": v(f, "PEDI") or "birth"} for f in k(r, "FAMC")],
                "fams": [ref(f["val"]) for f in k(r, "FAMS")],
                "src": citations(r),
                "objs": objets(r),
                "prive": v(r, "RESN") == "privacy",
            }
        elif r["tag"] == "FAM":
            F[r["xref"]] = {
                "id": r["xref"],
                "husb": ref(v(r, "HUSB")) or None,
                "wife": ref(v(r, "WIFE")) or None,
                "chil": [ref(c["val"]) for c in k(r, "CHIL")],
                "evts": [evenement(e, LIBELLES.get(e["tag"], e["tag"])) for e in r["kids"]
                         if e["tag"] in ("MARR", "DIV", "ENGA", "MARB")],
                "notes": [x["val"] for x in k(r, "NOTE")],
                "nchi": v(r, "NCHI"),
                "fratrie": v(r, "_FRATRIE"),
            }
        elif r["tag"] == "SOUR":
            S[r["xref"]] = {
                "id": r["xref"],
                "titl": v(r, "TITL"),
                "auth": v(r, "AUTH"),
                "publ": v(r, "PUBL"),
                "note": "\n".join(x["val"] for x in k(r, "NOTE")),
                "objs": [{"file": v(o, "FILE"), "titl": v(o, "TITL")} for o in k(r, "OBJE")],
            }
    # Les familles déclarées par l'enfant (FAMC) mais absentes de CHIL
    for p in P.values():
        for fc in p["famc"]:
            f = F.get(fc["f"])
            if f and p["id"] not in f["chil"]:
                f["chil"].append(p["id"])
    return P, F, S


# ---------------------------------------------------------------- lignées (couleurs)
def lignees(P, F, racine, grands_parents):
    """Associe chaque personne à l'une des lignées des grands-parents de la racine."""
    def parents(pid):
        out = []
        for fc in P[pid]["famc"]:
            f = F.get(fc["f"])
            if f:
                out += [x for x in (f["husb"], f["wife"]) if x]
        return out

    lig = {}
    for cle, gp in grands_parents.items():
        pile = [gp]
        while pile:
            x = pile.pop()
            if x in lig or x not in P:
                continue
            lig[x] = cle
            pile += parents(x)
    # la racine, ses parents, frères et sœurs : « souche »
    pile = [racine]
    while pile:
        x = pile.pop()
        if x in lig:
            continue
        lig[x] = "souche"
        pile += parents(x)
    # collatéraux : propagation par enfants, fratrie et conjoints
    change = True
    while change:
        change = False
        for f in F.values():
            membres = [x for x in [f["husb"], f["wife"]] + f["chil"] if x]
            connus = [lig[x] for x in membres if x in lig and lig[x] != "souche"]
            if not connus:
                continue
            for x in membres:
                if x not in lig:
                    lig[x] = connus[0]
                    change = True
    for pid in P:
        lig.setdefault(pid, "souche")
    return lig


def generations(P, F, racine):
    best = 0
    pile = [(racine, 1)]
    while pile:
        x, g = pile.pop()
        best = max(best, g)
        for fc in P[x]["famc"]:
            f = F.get(fc["f"])
            if f:
                for y in (f["husb"], f["wife"]):
                    if y:
                        pile.append((y, g + 1))
    return best


# ---------------------------------------------------------------- Geneanet (tests et pistes)
def _dates(d):
    """« v.1698-1766 », « ~1724 », « †1836 », « 1735 (†) » -> (naissance, décès, mort jeune)."""
    d = (d or "").strip()
    jeune = "(†)" in d
    d = d.replace("(†)", "").strip()
    b = x = ""
    if d.startswith("†") or d.startswith("(†"):
        x = d.strip("()†")
    elif "-" in d:
        b, x = d.split("-", 1)
    else:
        b = d
    return b.strip(), x.strip(), jeune


def _evt(txt, label):
    if not txt:
        return None
    m = re.search(r"(\d{4})", txt)
    an = int(m.group(1)) if m else None
    approx = bool(re.match(r"^(v\.|~|av)", txt.strip("†() "))) or "/" in txt
    av = "av" in txt
    return {"type": label, "raw": ("BEF " if av else "ABT " if approx else "") + (str(an) if an else ""),
            "date": ("avant " if av else "vers " if approx else "") + (str(an) if an else txt),
            "an": an, "approx": approx, "lieu": "", "lieuc": "", "adr": "", "cause": "", "note": "",
            "src": [], "objs": []}


def _norm(s):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", (s or "").upper()) if unicodedata.category(c) != "Mn")


COMMUNS = {"JOSEPH", "MARIE", "JEAN", "BAPTISTE", "?"}


def _meme(p, g, an):
    """Une personne réelle p correspond-elle à la piste (prénoms g, année an) ?"""
    a, b = set(re.split(r"[^A-Z?]+", _norm(p["given"]))) - {""}, set(re.split(r"[^A-Z?]+", _norm(g))) - {""}
    if not (a == b or (a & b) - COMMUNS):
        return False
    pa = p["birt"]["an"] if p.get("birt") else None
    return pa is None or an is None or abs(pa - an) <= 3


def fusionner_geneanet(P, F):
    """Facultatif : greffe les informations de geneanet.json (ignoré si le fichier est absent).

    Format : {"tests": {id: {"date", "res", "quoi"}},
              "cousinages": {id: [{"a": arbre, "u": url, "m": note}]}, "cousinages_date": "...",
              "pistes": [{"de": id, "arbre", "note", "sosa", "parents": {"pere": x, "mere": x},
                          "freres": [x], "fam": id_famille, "enfants": [x], "unions": [{"conj": x, "enfants": [x]}]}]}
    avec x = {"g": prénoms, "n": nom, "d": « 1734-1790 », « v.1700 », « †1836 »…, "sex": "M"|"F"}.
    Les pistes deviennent des cartes hachurées « piste Geneanet », jamais des faits.
    """
    src = DOSSIER / "geneanet.json"
    if not src.exists():
        return 0
    G = json.loads(src.read_text(encoding="utf-8"))
    for pid, t in G.get("tests", {}).items():
        if pid in P:
            P[pid]["gn"] = t
    for pid, lst in G.get("cousinages", {}).items():
        if pid in P:
            P[pid]["cous"] = {"date": G.get("cousinages_date", ""), "arbres": lst}
    n = [0]

    def nouvelle(x, piste, famc=None):
        n[0] += 1
        gid = f"G{n[0]}"
        b, d, jeune = _dates(x.get("d"))
        notes = []
        if jeune:
            notes.append("Mort en bas âge.")
        P[gid] = {"id": gid, "given": x.get("g") or "?", "surname": x.get("n") or "",
                  "noms": [{"given": x.get("g") or "?", "surname": x.get("n") or "", "type": "", "marnm": ""}],
                  "sex": x.get("sex", "U"), "birt": _evt(b, "Naissance"), "deat": _evt(d, "Décès"),
                  "occu": [], "evts": [], "notes": notes,
                  "famc": [{"f": famc, "pedi": "birth"}] if famc else [], "fams": [], "src": [], "objs": [],
                  "prive": False, "piste": piste}
        return gid

    nf = [0]

    def famille(h, w, piste):
        nf[0] += 1
        fid = f"GF{nf[0]}"
        F[fid] = {"id": fid, "husb": h, "wife": w, "chil": [], "evts": [], "notes": [], "nchi": "", "fratrie": "", "piste": True}
        for x in (h, w):
            if x:
                P[x]["fams"].append(fid)
        return fid

    def enfants(fid, liste, piste):
        f = F[fid]
        for x in liste:
            b = _evt(_dates(x.get("d"))[0], "")
            if any(_meme(P[c], x.get("g"), b["an"] if b else None) for c in f["chil"] if not P[c].get("piste")):
                continue  # déjà dans l'arbre (piste confirmée)
            c = nouvelle(x, piste, fid)
            f["chil"].append(c)

    for e in G.get("pistes", []):
        de = e["de"]
        if de not in P:
            continue
        piste = {"arbre": e.get("arbre", ""), "note": e.get("note", ""), "sosa": e.get("sosa"), "de": de}
        if e.get("parents") and not P[de]["famc"]:
            pa = e["parents"]
            h = nouvelle(pa["pere"], {**piste, "role": "parents"})
            w = nouvelle(pa["mere"], {**piste, "role": "parents"})
            fid = famille(h, w, piste)
            F[fid]["chil"].append(de)
            P[de]["famc"].append({"f": fid, "pedi": "birth"})
            enfants(fid, e.get("freres", []), {**piste, "role": "frere"})
        elif e.get("freres") and P[de]["famc"]:
            enfants(P[de]["famc"][0]["f"], e["freres"], {**piste, "role": "frere"})
        if e.get("fam") in F:
            enfants(e["fam"], e.get("enfants", []), {**piste, "role": "enfant"})
        for u in e.get("unions", []):
            c = nouvelle({**u["conj"], "sex": "F" if P[de]["sex"] == "M" else "M"}, {**piste, "role": "conjoint"})
            fid = famille(de, c, piste) if P[de]["sex"] == "M" else famille(c, de, piste)
            enfants(fid, u.get("enfants", []), {**piste, "role": "enfant"})
    return len([p for p in P.values() if p.get("piste")])


def _meme_cousin(p, g, an):
    """Comme _meme, mais accepte aussi des prénoms inclus l'un dans l'autre quand l'année concorde
    (« Jean Baptiste » = « Jean-Baptiste Joseph » né la même année)."""
    if _meme(p, g, an):
        return True
    a = set(re.split(r"[^A-Z?]+", _norm(p["given"]))) - {""}
    b = set(re.split(r"[^A-Z?]+", _norm(g))) - {""}
    pa = p["birt"]["an"] if p.get("birt") else None
    return bool(a and b and (a <= b or b <= a) and pa and an and abs(pa - an) <= 1)


def fusionner_cousins(P, F, racine):
    """Greffe la descendance relevée sur Geneanet (cousins.json) sous chaque ancêtre.

    Personnes et familles marquées « cousin » : masquées par défaut, affichées par le bouton Cousins.
    Une personne déjà dans arbre.ged (vérifiée) garde sa carte pleine ; on ne greffe que ce qui manque.
    Facultatif : ignoré si cousins.json est absent du dossier de l'arbre. Format :
    {"ancetres": [{"sosa": n, "racine": cle}], "personnes": {cle: {"nom", "g", "n", "sx", "nai": {"date", "lieu"},
     "dec": {...}, "src": [url], "arbres": [...], "cj": [conjoints], "un": [{"cj": index, "ch": [cle]}], "v": 1 si vivant}}}
    """
    src = DOSSIER / "cousins.json"
    if not src.exists():
        return 0
    C = json.loads(src.read_text(encoding="utf-8"))
    CP = C["personnes"]
    # numéros Sosa (filiation biologique d'abord)
    sosa, pile = {1: racine}, [1]
    while pile:
        n = pile.pop()
        fcs = sorted(P[sosa[n]]["famc"], key=lambda x: x.get("pedi") == "adopted")
        f = F.get(fcs[0]["f"]) if fcs else None
        if f:
            for k, x in ((2 * n, f["husb"]), (2 * n + 1, f["wife"])):
                if x and x in P:
                    sosa[k] = x
                    pile.append(k)
    compte = [0, 0]

    def an_de(e):
        m = re.search(r"(\d{4})", (e or {}).get("date", "") if isinstance(e, dict) else (e or ""))
        return int(m.group(1)) if m else None

    def evt(e, label):
        if not e:
            return None
        an = an_de(e)
        d = e.get("date", "")
        approx = bool(re.match(r"^(vers|ca|environ|avant|après|en)", d))
        raw = ("BEF " if d.startswith("avant") else "AFT " if d.startswith("après") else "ABT " if approx else "") + (str(an) if an else "")
        return {"type": label, "raw": raw, "date": d or ("†" if label == "Décès" else ""), "an": an, "approx": approx,
                "lieu": e.get("lieu", ""), "lieuc": e.get("lieu", ""), "adr": "", "cause": "", "note": "", "src": [], "objs": []}

    import hashlib

    def nouvelle(x, cousin, famc=None, graine=""):
        """Identifiant stable : dérivé de la fiche Geneanet (ou du parent et du nom), pour qu'un commentaire
        sur « C3f9a2 » vise toujours la même carte d'une régénération à l'autre."""
        compte[0] += 1
        s = x.get("src")
        base = (s[0] if isinstance(s, list) and s else s if isinstance(s, str) and s else "") or graine + "|" + (x.get("nom") or "")
        h = hashlib.sha1(base.encode("utf-8")).hexdigest()
        cid, k = "C" + h[:5], 5
        while cid in P:
            k += 1
            cid = "C" + h[:k]
        if x.get("v"):
            g, n, b, d = "(vivant·e)", x.get("nom", ""), None, None
        else:
            g, n = x.get("g") or "?", x.get("n") or ""
            b, d = evt(x.get("nai"), "Naissance"), evt(x.get("dec"), "Décès")
            if not b and x.get("d"):
                bb, dd, _ = _dates(x["d"])
                b, d = _evt(bb, "Naissance"), _evt(dd, "Décès")
        P[cid] = {"id": cid, "given": g, "surname": n, "noms": [{"given": g, "surname": n, "type": "", "marnm": ""}],
                  "sex": x.get("sx", "U"), "birt": b, "deat": d, "occu": [], "evts": [], "notes": [],
                  "famc": [{"f": famc, "pedi": "birth"}] if famc else [], "fams": [], "src": [], "objs": [],
                  "prive": bool(x.get("v")), "cousin": cousin}
        return cid

    def famille(h, w):
        compte[1] += 1
        fid = f"CF{compte[1]}"
        F[fid] = {"id": fid, "husb": h, "wife": w, "chil": [], "evts": [], "notes": [], "nchi": "", "fratrie": "", "cousin": True}
        for x in (h, w):
            if x:
                P[x]["fams"].append(fid)
        return fid

    def meta(x, sosa_anc):
        if x.get("v"):
            return {"vivant": True, "sosa": sosa_anc}
        return {"src": x.get("src", []), "arbres": x.get("arbres", []), "sosa": sosa_anc}

    vus = set()

    def greffe(pid, cid, sosa_anc):
        """pid : personne de l'arbre (réelle ou cousin) ; cid : nœud cousins.json correspondant."""
        if cid in vus:
            return
        vus.add(cid)
        x = CP[cid]
        for u in x.get("un", []):
            cj = x.get("cj", [])[u["cj"]] if u.get("cj", -1) >= 0 and u["cj"] < len(x.get("cj", [])) else None
            fid = None
            for f in P[pid]["fams"]:
                autre = F[f]["wife"] if F[f]["husb"] == pid else F[f]["husb"]
                if cj is None and not autre:
                    fid = f
                elif cj and autre and (cj.get("v") or _meme(P[autre], cj.get("g", ""), None)):  # conjoint : prénoms (le nom varie)
                    fid = f
                if fid:
                    break
            if not fid and len(P[pid]["fams"]) == 1 and not P[pid].get("cousin") and cj and not cj.get("v"):
                # personne réelle avec une seule union dont le conjoint n'est pas reconnu : on ne crée pas de doublon de couple
                f = P[pid]["fams"][0]
                autre = F[f]["wife"] if F[f]["husb"] == pid else F[f]["husb"]
                if not autre:
                    fid = f
            if not fid:
                c2 = nouvelle({**cj, "sx": "F" if P[pid]["sex"] == "M" else "M" if P[pid]["sex"] == "F" else "U"},
                              {"vivant": True, "sosa": sosa_anc} if cj and cj.get("v") else
                              {"src": [cj["src"]] if cj and cj.get("src") else [], "arbres": [], "sosa": sosa_anc, "conjoint": True}, graine=pid + "|cj") if cj else None
                fid = famille(pid, c2) if P[pid]["sex"] != "F" else famille(c2, pid)
            for ch in u["ch"]:
                y = CP.get(ch)
                if not y:
                    continue
                if y.get("id") in P:
                    greffe(y["id"], ch, sosa_anc)
                    continue
                an = an_de(y.get("nai")) if not y.get("v") else None
                g = y.get("g", "") if not y.get("v") else ""
                # même famille : prénom + année suffisent (l'orthographe du nom varie d'un arbre à l'autre)
                deja = next((c for c in F[fid]["chil"] if g and _meme_cousin(P[c], g, an)), None)
                if not deja:
                    deja = next((c for f in P[pid]["fams"] for c in F[f]["chil"] if g and _meme_cousin(P[c], g, an)), None)
                if deja:
                    greffe(deja, ch, sosa_anc)
                    continue
                c = nouvelle(y, meta(y, sosa_anc), fid, graine=pid + "|" + ch)
                F[fid]["chil"].append(c)
                greffe(c, ch, sosa_anc)

    # rattachement de chaque ancêtre par son nom et son année (les numéros de la collecte ne sont pas fiables)
    def cle_nom(s):
        return re.sub(r"[^A-Z]+", " ", _norm((s or "").replace("Œ", "OE").replace("œ", "oe"))).strip()
    num = {v: k for k, v in sosa.items()}
    index = {}
    for pid, p in P.items():
        if not p.get("piste") and not p.get("cousin"):
            index.setdefault(cle_nom(p["given"] + " " + p["surname"]), []).append(pid)
    # lien exact : la fiche de départ de la collecte est le cousinage accepté pour cette personne (geneanet.json)
    from urllib.parse import urlparse, parse_qs

    def cle_url(u):
        q = parse_qs(urlparse(u).query)
        return "|".join([urlparse(u).path.strip("/"), (q.get("n") or [""])[0].lower(), (q.get("p") or [""])[0].lower(),
                         (q.get("oc") or ["0"])[0] or "0"])
    par_url = {}
    gj = DOSSIER / "geneanet.json"
    if gj.exists():
        for pid, lst in json.loads(gj.read_text(encoding="utf-8")).get("cousinages", {}).items():
            for e in lst:
                if e.get("u") and pid in P:
                    par_url[cle_url(e["u"])] = pid
    sans = []
    for a in C.get("ancetres", []):
        r = CP[a["racine"]]
        an_r = an_de(r.get("nai"))
        approx_r = bool(re.match(r"^(vers|avant|après|en |ca)", (r.get("nai") or {}).get("date", "")))

        def concorde(x):
            """Années de naissance compatibles (homonymes : un porteur du même nom né en 1684 n'est pas celui de 1870)."""
            b = P[x].get("birt") or {}
            if not an_r or not b.get("an"):
                return True
            return abs(b["an"] - an_r) <= (20 if approx_r or b.get("approx") else 3)
        pid = next((par_url[cle_url(u)] for u in (r.get("src") if isinstance(r.get("src"), list) else [])
                    if cle_url(u) in par_url and concorde(par_url[cle_url(u)])), None)
        pid = pid or (r.get("id") if r.get("id") in P and concorde(r["id"]) else None)
        if not pid:
            cands = index.get(cle_nom(r.get("nom", "")), [])
            an = an_de(r.get("nai"))
            cands = [c for c in cands if concorde(c)]
            ancs = [c for c in cands if c in num]
            pid = (ancs or cands or [None])[0]
        if pid:
            greffe(pid, a["racine"], num.get(pid, a["sosa"]))
        else:
            sans.append(r.get("nom"))
    if sans:
        print("cousins : ancêtres non retrouvés dans l'arbre :", ", ".join(sans))
    return compte[0]


def config_page(cfg, quarts):
    """Réglages transmis aux gabarits HTML (titres, quartiers et leurs couleurs, liens facultatifs)."""
    return {"titre": cfg["titre"], "titre_almanach": cfg["titre_almanach"], "nom_famille": cfg["nom_famille"],
            "quartiers": quarts, "recherche_archives": cfg.get("recherche_archives"),
            "lien_recit": cfg.get("lien_recit"), "liens_externes": cfg.get("liens_externes") or {}}


def main():
    cfg = preparer()
    P, F, S = extraire()
    racine = cfg["racine"]
    if racine not in P:
        raise SystemExit(f"config.json : la racine « {racine} » n'existe pas dans {GED.name}")
    quarts = quartiers(P, F, cfg, racine)
    gps = {q["cle"]: q["gp"] for q in quarts}
    nb_gen = generations(P, F, racine)
    nb_pers, nb_fam = len(P), len(F)
    nb_pistes = fusionner_geneanet(P, F)
    nb_cousins = fusionner_cousins(P, F, racine)
    lig = lignees(P, F, racine, gps)
    for pid, p in P.items():
        p["lig"] = lig[pid]
    annees = [p["birt"]["an"] for p in P.values() if p["birt"] and p["birt"]["an"] and not p.get("piste") and not p.get("cousin")]
    docs = {o["file"] for s in S.values() for o in s["objs"]}
    for p in P.values():
        for e in [p["birt"], p["deat"]] + p["evts"]:
            if e:
                docs |= {o["file"] for o in e["objs"]}
        docs |= {o["file"] for o in p["objs"]}
    for f in F.values():
        for e in f["evts"]:
            docs |= {o["file"] for o in e["objs"]}
    docs = sorted(docs)
    stats = {
        "personnes": nb_pers,
        "familles": nb_fam,
        "sources": len(S),
        "documents": len(docs),
        "plus_ancien": min(annees) if annees else None,
        "generations": nb_gen,
        "pistes": nb_pistes,
        "cousins": nb_cousins,
        "testes": sum(1 for p in P.values() if p.get("gn")),
    }
    lieux = json.loads((DOSSIER / "lieux.json").read_text(encoding="utf-8")) if (DOSSIER / "lieux.json").exists() else {}
    data = {"P": P, "F": F, "S": S, "L": lieux, "racine": racine, "gps": gps, "stats": stats,
            "config": config_page(cfg, quarts)}
    gabarit = (ICI / "vue" / "gabarit.html").read_text(encoding="utf-8")
    js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    SORTIE.write_text(gabarit.replace("/*__DONNEES__*/null", js), encoding="utf-8")
    print(f"{SORTIE.name} : {stats}")
    # l'almanach ne compte que l'arbre (sans les cousins Geneanet)
    ecrire_almanach({**data, "P": {k: v for k, v in P.items() if not v.get("cousin")},
                     "F": {k: v for k, v in F.items() if not v.get("cousin")}})


def coords_lieux(P):
    """Lieu (PLAC complet) -> [longitude, latitude], d'après le cache de generer-carte.py."""
    cache_f = DOSSIER / "lieux-coords.json"
    cache = json.loads(cache_f.read_text(encoding="utf-8")) if cache_f.exists() else {}
    out = {}
    for p in P.values():
        for e in [p["birt"], p["deat"]] + p["evts"]:
            plac = e and e["lieu"]
            if not plac or plac in out or plac.startswith("{"):
                continue
            parts = [x.strip() for x in plac.split(",")]
            nom = re.sub(r"\s*\(.*?\)", "", parts[0]).strip()
            if re.match(r"^\d", nom) and len(parts) > 1:
                nom, parts = parts[1], parts[1:]
            dep = parts[1] if len(parts) > 1 and re.match(r"^\d{2}$", parts[1]) else None
            pays = parts[-1] if len(parts) > 1 else "France"
            c = cache.get(f"{nom}|{dep or pays}")
            if c:
                out[plac] = c
    return out


def ecrire_almanach(data):
    """statistiques.html : l'almanach (statistiques et visualisations) à partir des mêmes données."""
    gab = ICI / "vue" / "stats-gabarit.html"
    if not gab.exists():
        return
    d = {**data, "coords": coords_lieux(data["P"])}
    d.pop("S", None)
    d.pop("L", None)
    js = json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
    sortie = DOSSIER / "statistiques.html"
    sortie.write_text(gab.read_text(encoding="utf-8").replace("/*__DONNEES__*/null", js), encoding="utf-8")
    print(f"{sortie.name} : {len(d['coords'])} lieux géolocalisés")


if __name__ == "__main__":
    main()
