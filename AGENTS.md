# Consignes pour l'agent (Codex et autres agents)

Ce dépôt sert à reconstruire un arbre généalogique à partir des actes originaux. Les skills de `.agents/skills/` décrivent chaque tâche ; ces règles valent pour toutes.

Ce fichier reprend `CLAUDE.md` (consignes pour Claude Code) : toute modification se reporte dans les deux.

1. **Pas de fait sans acte.** Une date, un lieu ou une filiation n'entre dans `arbre.ged` comme fait que si un acte a été lu. Une information venue d'un arbre en ligne porte la note `En attente de vérification (Geneanet)` avec l'URL exacte de la fiche.
2. **Chaque acte lu est archivé** dans `documents/` (`AAAA-MM-JJ_type_NOM-Prenom_Commune.png`) et lié dans `arbre.ged` (`SOUR` avec `PAGE` = acte et vue, `OBJE`/`FILE`).
3. **Chaque page consultée est notée dans `SOURCES.md`**, recherches négatives comprises, avec cote, vue et lien direct.
4. **Vie privée.** Les personnes vivantes portent `1 RESN privacy`. Ne jamais versionner ni partager `arbre.ged`, `documents/`, `courriers/`, les pages HTML générées ; partager seulement l'export filtré (skill `export-prive`).
5. **Aucune action sur un site tiers à la place de l'utilisateur** (valider un cousinage, envoyer un message, publier un arbre). L'agent lit, compare et rédige des brouillons.
6. **Après chaque lot de modifications** : `python verifier-arbre.py` (0 anomalie), puis régénérer les vues (skill `regenerer-vues`).
7. Ne jamais inventer : ni date, ni cote, ni URL, ni adresse. Ce qu'on ne sait pas reste vide ou entre crochets à compléter.

Conventions GEDCOM : lieux `Commune, 59, Nord, France` ; dates GEDCOM (`12 MAR 1893`, `ABT 1800`, `BEF 1840`) ; adoption `2 PEDI adopted` sous `FAMC` ; fratrie vérifiée `1 _FRATRIE complète` (ou `incomplète …`) sur la famille ; nombre d'enfants déclaré `1 NCHI`.
