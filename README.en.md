# Sosa Nostra

[Français](README.md) · **English**

![An old burgundy leather-bound register lying open on a black stone plinth, with a tree of glowing filaments rising from its pages](docs/couverture.png)

Tools and a method to rebuild your family tree with an AI coding agent (Claude Code or Codex). The agent looks up records in online archives, saves them, keeps a log of sources and updates a GEDCOM file. Python scripts then turn that file into an interactive tree, a statistical family almanac and a migration map.

One rule shapes everything else: **no fact without a record**. Anything that comes from an online tree or from family memory is a lead, flagged as such until an original record confirms it.

> **Language note.** The scripts, the generated pages and the skills are written in French, and the method is designed around French civil registration (état civil, departmental archives, *tables décennales*). The approach itself works anywhere; adapting it to another country mostly means rewriting the skills for your own archives.

## What's in the repository

```
sosa-nostra/
├── generer-vue.py          arbre.ged → arbre.html (interactive tree) + statistiques.html (almanac)
├── generer-carte.py        arbre.ged → carte.html (where the ancestors lived, generation by generation)
├── verifier-arbre.py       integrity audit: links, sexes, GEDCOM levels, missing documents
├── export/export_geneanet.py  filtered GEDCOM for sharing (living people, recent records and addresses removed)
├── configuration.py        reads config.json (shared by all scripts)
├── config.exemple.json     configuration template
├── vue/                    HTML templates (tree, almanac, map)
├── exemple/                FICTITIOUS demo tree (33 people, 6 generations)
├── .claude/skills/         the method, as Claude Code skills
├── .agents/skills/         the same skills, for Codex
├── CLAUDE.md               general rules for the agent (Claude Code)
└── AGENTS.md               the same rules, for Codex
```

## Quick start

Requirements: **Python 3.8 or later**, standard library only (no `pip install`). Map geocoding queries `geo.api.gouv.fr` (network needed for new places; offline, only the cache is used). The HTML pages load Google Fonts and, for the map, Leaflet and online map tiles. Note that the place names in your tree are sent to `geo.api.gouv.fr` to be placed on the map, including those of a GEDCOM file received from someone else.

### Try the demo tree

```
python verifier-arbre.py exemple
python generer-carte.py exemple
python generer-vue.py exemple
python export/export_geneanet.py exemple
```

Then open `exemple/arbre.html`, `exemple/statistiques.html` and `exemple/carte.html` in a browser (double-click, no server needed).

### With your own tree

1. Export your tree as GEDCOM from your genealogy software (or start from scratch with the agent) and save it as `arbre.ged` at the root of the repository. Records go into `documents/`.
2. Copy `config.exemple.json` to `config.json` and adapt it:
   - `racine`: GEDCOM ID of the starting person (Sosa 1), for example `I1`;
   - `nom_famille`, `titre`, `titre_almanach`: page titles;
   - `quartiers`: the lines of the four grandparents (`cle` in lowercase, `grand_parent` = GEDCOM ID, `nom` = long label for legends, `court` = short label for filters, `couleur` and `couleur_sombre`). Any omitted field is derived from the tree: without `quartiers`, the root's four grandparents are taken in Sosa order 4 to 7;
   - `lieux_manuels`: `[longitude, latitude]` coordinates for places outside France;
   - `recherche_archives`: search link shown on each place of residence (`{lieu}` is replaced by the town), or `null`;
   - `lien_recit`: link to a family story in the tree header, or `null`;
   - `liens_externes`: links shown on a person's card, with the variables `{nom}`, `{prenom}`, `{lieu}` and `{arbre}` (replaced and URL-encoded). The defaults point to Geneanet: `recherche_individu` (search for the person), `cartes_postales` (old postcards of a place) and `arbre_membre` (the person in a member's tree, for leads and cousin matches). Set a key to `null` or `false` to hide that link; `"liens_externes": null` hides them all. Only `http:` and `https:` URLs are accepted;
   - `export`: thresholds and private words for the filtered export.
3. Run the scripts without arguments (the default folder is the repository root):
   ```
   python verifier-arbre.py
   python generer-carte.py
   python generer-vue.py
   ```
4. Open `arbre.html`, `statistiques.html` and `carte.html`.

GEDCOM conventions expected: places formatted as `Town, 59, Nord, France` (the département number is used for geocoding), living people marked `1 RESN privacy`, documents linked with `OBJE` / `FILE documents/…`, unverified leads flagged with the note `En attente de vérification (Geneanet)`.

Optional files, read if present in the tree folder: `lieux.json` (texts and pictures of places), `geneanet.json` (tests, cousin matches and leads collected on Geneanet, shown as hatched cards) and `cousins.json` (descendants of ancestors collected online). Their formats are described in `generer-vue.py` (`fusionner_geneanet`, `fusionner_cousins`).

## The skills

In Claude Code, opened at the root of the repository, the skills trigger on their own from your request ("find the marriage record of…") or by name (`/chercher-acte`).

With Codex, OpenAI's coding agent, available with a ChatGPT account, it works the same way: open the repository folder in Codex and make your request. Codex reads the rules in `AGENTS.md` and the skills in `.agents/skills/`, copies of `CLAUDE.md` and `.claude/skills/`: any change must be made in both.

| Skill | Purpose |
|---|---|
| `chercher-acte` | Find a record in online archives: decennial indexes then registers, call number, image number and direct link, capture saved in `documents/`, source and transcription in `arbre.ged`, a line in `SOURCES.md` even when nothing is found |
| `verifier-piste-geneanet` | Use an online tree: exact URL, whole record noted, additions flagged "pending verification", confirmed or refuted on the original record, homonym pitfalls |
| `trier-cousinages` | Sort cousin-match proposals against `arbre.ged`, review the uncertain ones, produce a validation report; no action on the third-party site |
| `courrier-archives` | Draft a request to a town hall or an archives service when the register is not online (who can obtain which record, proof of descent to enclose) |
| `export-prive` | Produce the filtered export before any sharing and review its report |
| `regenerer-vues` | Check the tree, then regenerate the map, tree and almanac after each batch of changes |

`exemple/SOURCES.md` shows the format of the source log.

## Privacy

A family tree holds personal data about living people: births, marriages, divorces, adoptions, addresses. **It must never go into a Git repository**, not even a private one.

The `.gitignore` excludes it by default: `*.ged`, `config.json`, `documents/`, `SOURCES.md`, `TODO.md`, `COUSINAGES*.md`, `PISTES*.md`, `courriers/`, `recits/`, `cousins/`, `geneanet*.json`, `cousins*.json`, `lieux.json`, `lieux-coords.json` and the generated pages (`arbre.html`, `statistiques.html`, `carte.html`). Only the fictitious tree in `exemple/` is versioned. Check `git status` before every commit.

The generated HTML pages contain the whole tree, living people included: keep them to yourself. To share your tree, use the filtered export (`export-prive`) and review its report.

## Why "Sosa Nostra"

The **Sosa-Stradonitz** numbering gives each ancestor a number: you are 1, your father 2, your mother 3; the father of person n is 2n and the mother 2n + 1. "Sosa Nostra" is our family, numbered: a family business you don't share with just anyone.

## Credits

Created by Romain Delfosse — https://www.romaindelfosse.fr

The map view uses [Leaflet](https://leafletjs.com) and Esri tiles; geocoding uses the French "Découpage administratif" API (geo.api.gouv.fr).

MIT License (see `LICENSE`).
