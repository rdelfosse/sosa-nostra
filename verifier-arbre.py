# -*- coding: utf-8 -*-
"""Vérifie l'intégrité structurelle, généalogique et documentaire de arbre.ged.

Usage : python verifier-arbre.py [dossier]
Code de sortie 1 en cas d'anomalie (liens familiaux asymétriques, sexe incohérent,
saut de niveau GEDCOM, document cité mais absent de documents/).
"""
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import configuration

ROOT, CFG = configuration.charger()
GED = ROOT / "arbre.ged"
DOCS = ROOT / "documents"
RACINE = "@%s@" % CFG["racine"]


def parse_year(date_str):
    if not date_str:
        return None
    m = re.search(r"\b(1[4-9]\d\d|20\d\d)\b", date_str)
    return int(m.group(1)) if m else None


def main():
    if not GED.exists():
        sys.exit(f"Fichier introuvable : {GED}")
    lines = GED.read_text(encoding="utf-8-sig").splitlines()

    records = {}
    cur_id, cur_type, cur_lines = None, None, []
    level_jumps = []
    prev_lvl = 0

    for idx, line in enumerate(lines, 1):
        if not line.strip():
            continue
        m = re.match(r"^(\d+)\s+(?:(@[^@]+@)\s+)?(\S+)(?:\s+(.*))?$", line)
        if not m:
            continue
        lvl, xref, tag, val = int(m.group(1)), m.group(2), m.group(3), m.group(4) or ""
        if lvl > 0 and lvl > prev_lvl + 1:
            level_jumps.append((idx, cur_id, prev_lvl, lvl, line[:90]))
        prev_lvl = lvl
        if lvl == 0:
            if cur_id is not None:
                records[cur_id] = (cur_type, cur_lines)
            cur_id = xref if xref else None
            cur_type = tag
            cur_lines = []
        elif cur_id is not None:
            cur_lines.append((lvl, tag, val))
    if cur_id is not None:
        records[cur_id] = (cur_type, cur_lines)

    indis, fams, sours = {}, {}, {}
    for rid, (rtype, rlines) in records.items():
        if rtype == "INDI":
            d = {"name": "", "sex": "", "birt": "", "deat": "", "famc": [], "fams": [], "unv": False}
            ev = None
            for lvl, tag, val in rlines:
                if lvl == 1:
                    ev = tag
                    if tag == "NAME" and not d["name"]:
                        d["name"] = val.strip()
                    elif tag == "SEX":
                        d["sex"] = val.strip()
                    elif tag == "FAMC":
                        d["famc"].append(val.strip())
                    elif tag == "FAMS":
                        d["fams"].append(val.strip())
                    elif tag == "NOTE" and ("En attente de vérification (Geneanet)" in val or "non confirmé par un acte" in val):
                        d["unv"] = True
                elif lvl == 2 and tag == "DATE":
                    if ev in ("BIRT", "CHR") and not d["birt"]:
                        d["birt"] = val.strip()
                    elif ev in ("DEAT", "BURI") and not d["deat"]:
                        d["deat"] = val.strip()
            indis[rid] = d
        elif rtype == "FAM":
            d = {"husb": None, "wife": None, "chil": []}
            for lvl, tag, val in rlines:
                if lvl == 1:
                    if tag == "HUSB":
                        d["husb"] = val.strip()
                    elif tag == "WIFE":
                        d["wife"] = val.strip()
                    elif tag == "CHIL":
                        d["chil"].append(val.strip())
            fams[rid] = d
        elif rtype == "SOUR":
            sours[rid] = True

    errors = defaultdict(list)
    if level_jumps:
        errors["gedcom_level_jumps"] = [f"L{ln} {rid}: {p}->{c} ({txt})" for ln, rid, p, c, txt in level_jumps]

    # Symmetric family links & sex coherence
    for iid, p in indis.items():
        for fid in p["famc"]:
            if fid not in fams:
                errors["broken_famc"].append(f"{iid} -> {fid}")
            elif iid not in fams[fid]["chil"]:
                errors["asymmetric_famc"].append(f"{iid} FAMC {fid} absent de CHIL")
        for fid in p["fams"]:
            if fid not in fams:
                errors["broken_fams"].append(f"{iid} -> {fid}")
            elif iid not in (fams[fid]["husb"], fams[fid]["wife"]):
                errors["asymmetric_fams"].append(f"{iid} FAMS {fid} absent de HUSB/WIFE")

    for fid, f in fams.items():
        if f["husb"]:
            if f["husb"] not in indis:
                errors["broken_husb"].append(f"{fid} -> {f['husb']}")
            else:
                if indis[f["husb"]]["sex"] == "F":
                    errors["sex_mismatch"].append(f"{fid} HUSB {f['husb']} ({indis[f['husb']]['name']}) est F")
                if fid not in indis[f["husb"]]["fams"]:
                    errors["asymmetric_husb"].append(f"{fid} HUSB {f['husb']} sans FAMS")
        if f["wife"]:
            if f["wife"] not in indis:
                errors["broken_wife"].append(f"{fid} -> {f['wife']}")
            else:
                if indis[f["wife"]]["sex"] == "M":
                    errors["sex_mismatch"].append(f"{fid} WIFE {f['wife']} ({indis[f['wife']]['name']}) est M")
                if fid not in indis[f["wife"]]["fams"]:
                    errors["asymmetric_wife"].append(f"{fid} WIFE {f['wife']} sans FAMS")
        for c in f["chil"]:
            if c not in indis:
                errors["broken_chil"].append(f"{fid} -> {c}")
            elif fid not in indis[c]["famc"]:
                errors["asymmetric_chil"].append(f"{fid} CHIL {c} sans FAMC")

    # Document files check
    ged_files = set()
    for line in lines:
        m = re.search(r"FILE\s+(.+)$", line)
        if m:
            ged_files.add(os.path.basename(m.group(1).strip().replace("\\", "/")))
    disk_docs = {f.name for f in DOCS.iterdir() if f.is_file()} if DOCS.exists() else set()
    missing_docs = sorted(ged_files - disk_docs)
    unref_docs = sorted(disk_docs - ged_files)
    if missing_docs:
        errors["missing_documents"] = missing_docs

    # Sosa stats & quarters
    sosa_by_indi = defaultdict(list)
    if RACINE not in indis:
        sys.exit(f"config.json : la racine {RACINE} n'existe pas dans {GED.name}")
    q = [(RACINE, 1, 1)]
    seen_slots = set()
    max_gen = 0
    while q:
        iid, sosa, gen = q.pop(0)
        if iid not in indis:
            continue
        sosa_by_indi[iid].append(sosa)
        max_gen = max(max_gen, gen)
        if indis[iid]["famc"]:
            fid = indis[iid]["famc"][0]
            if fid in fams:
                for parent, ns in ((fams[fid]["husb"], sosa * 2), (fams[fid]["wife"], sosa * 2 + 1)):
                    if parent and (parent, ns) not in seen_slots:
                        seen_slots.add((parent, ns))
                        q.append((parent, ns, gen + 1))

    def branch_count(start_id):
        bq = [(start_id, 0)]
        bseen = set()
        md = 0
        while bq:
            u, d = bq.pop(0)
            if u not in indis:
                continue
            bseen.add(u)
            md = max(md, d)
            if indis[u]["famc"] and indis[u]["famc"][0] in fams:
                f = fams[indis[u]["famc"][0]]
                if f["husb"]:
                    bq.append((f["husb"], d + 1))
                if f["wife"]:
                    bq.append((f["wife"], d + 1))
        return len(bseen), md

    print(f"=== AUDIT ARBRE.GED ===")
    print(f"Individus : {len(indis)} | Familles : {len(fams)} | Sources : {len(sours)}")
    print(f"Ancêtres Sosa uniques : {len(sosa_by_indi)} ({sum(len(v) for v in sosa_by_indi.values())} cases, {max_gen} générations)")
    print(f"Sosa en attente Geneanet : {sum(1 for i in sosa_by_indi if indis[i]['unv'])}")
    print(f"Documents liés : {len(ged_files & disk_docs)} / {len(disk_docs)} (manquants : {len(missing_docs)}, non référencés : {len(unref_docs)})")
    print("\nQuartiers (G3) :")
    # quartiers : grands-parents donnés dans config.json, sinon Sosa 4 à 7
    par_sosa = {s: i for i, ss in sosa_by_indi.items() for s in ss}
    quartiers = configuration.quartiers(CFG, [par_sosa.get(s, "").strip("@") or None for s in (4, 5, 6, 7)],
                                        lambda x: "")
    for qu in quartiers:
        iid = "@%s@" % qu["gp"]
        if iid in indis:
            nom = indis[iid]["name"].replace("/", "").strip()
            label = nom if qu["nom"] in configuration.ROLES else f"{qu['nom']} ({nom})"
            cnt, md = branch_count(iid)
            print(f"  - {label:26s} : {cnt:3d} ancêtres uniques (G{3 + md})")

    if errors:
        print("\n[!] ANOMALIES DÉTECTÉES :")
        for k, v in sorted(errors.items()):
            print(f"  {k} ({len(v)}) :")
            for item in v[:10]:
                print(f"    - {item}")
        sys.exit(1)
    else:
        print("\n[OK] Aucune anomalie structurelle, aucune erreur de sexe, 0 saut de niveau GEDCOM, 0 document manquant.")


if __name__ == "__main__":
    main()
