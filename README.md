# Sosa Nostra

**Français** · [English](README.en.md)

![Un vieux registre relié de cuir bordeaux, ouvert sur un socle de pierre noire, d'où s'élève un arbre de filaments lumineux](docs/couverture.png)

Outillage et méthode pour reconstruire son arbre généalogique avec un agent IA de programmation (Claude Code ou Codex) : l'agent cherche les actes dans les archives en ligne, les archive, tient le journal des sources et met à jour un fichier GEDCOM ; des scripts Python en tirent un arbre interactif, un almanach statistique et une carte des migrations.

Une seule règle, qui structure tout le reste : **pas de fait sans acte**. Ce qui vient d'un arbre en ligne ou d'un souvenir est une piste, marquée comme telle jusqu'à ce qu'un acte original la confirme.

## Ce que contient le dépôt

```
sosa-nostra/
├── generer-vue.py          arbre.ged → arbre.html (arbre interactif) + statistiques.html (almanach)
├── generer-carte.py        arbre.ged → carte.html (lieux de vie des ancêtres, génération par génération)
├── verifier-arbre.py       audit d'intégrité : liens, sexes, niveaux GEDCOM, documents manquants
├── export/export_geneanet.py  GEDCOM filtré pour le partage (vivants, actes récents, adresses retirés)
├── configuration.py        lecture de config.json (commun aux scripts)
├── config.exemple.json     modèle de configuration
├── vue/                    gabarits HTML (arbre, almanach, carte)
├── exemple/                arbre FICTIF de démonstration (33 personnes, 6 générations)
├── .claude/skills/         la méthode, en skills pour Claude Code
├── .agents/skills/         les mêmes skills, pour Codex
├── CLAUDE.md               règles générales pour l'agent (Claude Code)
└── AGENTS.md               les mêmes règles, pour Codex
```

## Démarrage rapide

Prérequis : **Python 3.8 ou plus récent**, bibliothèque standard seulement (aucun `pip install`). Le géocodage de la carte interroge `geo.api.gouv.fr` (réseau nécessaire pour les nouvelles communes ; hors ligne, seul le cache est utilisé). Les pages HTML chargent des polices Google Fonts et, pour la carte, Leaflet et des fonds de carte en ligne. Attention : les noms de lieux de votre arbre sont envoyés à `geo.api.gouv.fr` pour être placés sur la carte, y compris ceux d'un fichier GEDCOM reçu d'un tiers.

### Essayer avec l'arbre d'exemple

```
python verifier-arbre.py exemple
python generer-carte.py exemple
python generer-vue.py exemple
python export/export_geneanet.py exemple
```

Puis ouvrir `exemple/arbre.html`, `exemple/statistiques.html` et `exemple/carte.html` dans un navigateur (double-clic, sans serveur).

### Avec son propre arbre

1. Exporter son arbre au format GEDCOM depuis son logiciel (ou partir de zéro avec l'agent) et l'enregistrer sous `arbre.ged` à la racine du dépôt. Les actes vont dans `documents/`.
2. Copier `config.exemple.json` en `config.json` et l'adapter :
   - `racine` : identifiant GEDCOM de la personne de départ (Sosa 1), par exemple `I1` ;
   - `nom_famille`, `titre`, `titre_almanach` : titres des pages ;
   - `quartiers` : les lignées des quatre grands-parents (`cle` en minuscules, `grand_parent` = identifiant GEDCOM, `nom` long pour les légendes, `court` pour les filtres, `couleur` et `couleur_sombre`). Tout champ omis est déduit de l'arbre : sans `quartiers`, les quatre grands-parents de la racine sont pris dans l'ordre Sosa 4 à 7 ;
   - `lieux_manuels` : coordonnées `[longitude, latitude]` des lieux hors de France ;
   - `recherche_archives` : lien de recherche affiché sur chaque lieu de vie (`{lieu}` remplacé par la commune), ou `null` ;
   - `lien_recit` : lien vers un récit familial dans l'en-tête de l'arbre, ou `null` ;
   - `liens_externes` : liens affichés sur la fiche d'une personne, avec les variables `{nom}`, `{prenom}`, `{lieu}` et `{arbre}` (remplacées et encodées). Par défaut, ceux de Geneanet : `recherche_individu` (recherche de la personne), `cartes_postales` (cartes postales anciennes d'un lieu de vie) et `arbre_membre` (fiche dans l'arbre d'un membre, pour les pistes et les cousinages). Mettre une clé à `null` ou `false` masque ce lien ; `"liens_externes": null` les masque tous. Seules les URL `http:` ou `https:` sont acceptées ;
   - `export` : seuils et mots privés de l'export filtré.
3. Lancer les scripts sans argument (le dossier par défaut est la racine du dépôt) :
   ```
   python verifier-arbre.py
   python generer-carte.py
   python generer-vue.py
   ```
4. Ouvrir `arbre.html`, `statistiques.html` et `carte.html`.

Conventions attendues dans le GEDCOM : lieux au format `Commune, 59, Nord, France` (le numéro de département sert au géocodage), personnes vivantes marquées `1 RESN privacy`, documents liés par `OBJE` / `FILE documents/…`, pistes non vérifiées signalées par une note `En attente de vérification (Geneanet)`.

Fichiers facultatifs, lus s'ils existent dans le dossier de l'arbre : `lieux.json` (textes et images des lieux de vie), `geneanet.json` (tests, cousinages et pistes relevés sur Geneanet, affichés en cartes hachurées) et `cousins.json` (descendance des ancêtres relevée en ligne). Leurs formats sont décrits dans `generer-vue.py` (`fusionner_geneanet`, `fusionner_cousins`).

## Les skills

Dans Claude Code, ouvert à la racine du dépôt, les skills se déclenchent d'eux-mêmes selon la demande (« cherche l'acte de mariage de… ») ou s'appellent par leur nom (`/chercher-acte`).

Avec Codex, l'agent de programmation d'OpenAI, accessible avec un compte ChatGPT, c'est la même chose : ouvrir le dossier du dépôt dans Codex et formuler la demande. Codex lit les règles dans `AGENTS.md` et les skills dans `.agents/skills/`, copies de `CLAUDE.md` et de `.claude/skills/` : toute modification se reporte dans les deux.

| Skill | Rôle |
|---|---|
| `chercher-acte` | Trouver un acte aux archives en ligne : tables décennales puis registres, cote, vue et lien direct, capture dans `documents/`, source et transcription dans `arbre.ged`, ligne dans `SOURCES.md` même quand on ne trouve rien |
| `verifier-piste-geneanet` | Exploiter un arbre en ligne : URL exacte, fiche relevée en entier, ajout marqué « en attente de vérification », confirmation ou réfutation sur l'acte, pièges des homonymes |
| `trier-cousinages` | Trier les propositions de cousinage contre `arbre.ged`, relire les cas incertains, produire un rapport de validation ; aucune action sur le site tiers |
| `courrier-archives` | Rédiger une demande d'acte à une mairie ou à un service d'archives quand le registre n'est pas en ligne (qui peut obtenir quoi, pièces de filiation à joindre) |
| `export-prive` | Produire l'export filtré avant tout partage et relire son rapport |
| `regenerer-vues` | Vérifier l'arbre puis régénérer carte, arbre et almanach après chaque lot de modifications |

`exemple/SOURCES.md` montre la forme du journal des sources.

## Vie privée

Un arbre généalogique contient des données personnelles de personnes vivantes : naissances, mariages, divorces, adoptions, adresses. **Elles ne doivent jamais entrer dans un dépôt Git**, même privé.

Le `.gitignore` les exclut par défaut : `*.ged`, `config.json`, `documents/`, `SOURCES.md`, `TODO.md`, `COUSINAGES*.md`, `PISTES*.md`, `courriers/`, `recits/`, `cousins/`, `geneanet*.json`, `cousins*.json`, `lieux.json`, `lieux-coords.json` et les pages générées (`arbre.html`, `statistiques.html`, `carte.html`). Seul l'arbre fictif du dossier `exemple/` est versionné. Avant chaque commit, vérifier `git status`.

Les pages HTML générées contiennent tout l'arbre, vivants compris : les garder pour soi. Pour partager l'arbre, utiliser l'export filtré (`export-prive`) et relire son rapport.

## Pourquoi « Sosa Nostra »

La numérotation **Sosa-Stradonitz** donne à chaque ancêtre un numéro : vous êtes le 1, votre père le 2, votre mère le 3, le père d'une personne n a le numéro 2n et sa mère 2n + 1. « Sosa Nostra », c'est notre famille numérotée : une affaire de famille qu'on ne divulgue pas à n'importe qui.

## Crédits

Créé par Romain Delfosse — https://www.romaindelfosse.fr

La vue de la carte utilise [Leaflet](https://leafletjs.com) et des fonds de carte Esri ; le géocodage, l'API Découpage administratif (geo.api.gouv.fr).

Licence MIT (voir `LICENSE`).
