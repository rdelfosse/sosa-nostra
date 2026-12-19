---
name: regenerer-vues
description: Après une série de modifications de arbre.ged, vérifier l'intégrité de l'arbre puis régénérer la carte, l'arbre interactif et l'almanach. Utiliser quand l'utilisateur dit « régénère », « mets à jour la vue », « vérifie l'arbre », ou à la fin de chaque lot d'ajouts (actes, pistes, corrections).
---

# Vérifier et régénérer les vues

Dans l'ordre, depuis la racine du dépôt (ajouter le dossier de l'arbre en argument s'il n'est pas à la racine, par exemple `exemple`) :

```
python verifier-arbre.py
python generer-carte.py
python generer-vue.py
```

1. **`verifier-arbre.py`** : liens familiaux symétriques (FAMC/CHIL, FAMS/HUSB/WIFE), sexe cohérent avec le rôle dans le couple, pas de saut de niveau GEDCOM, chaque fichier cité par `OBJE`/`FILE` présent dans `documents/`. Code de sortie 1 et liste des anomalies sinon : **corriger avant de continuer**. Il affiche aussi le nombre d'ancêtres Sosa, de générations, de pistes « en attente » et la profondeur de chaque quartier.
2. **`generer-carte.py`** : géocode les nouvelles communes (geo.api.gouv.fr, il faut le réseau ; le cache `lieux-coords.json` sert hors ligne) puis écrit `carte.html`. Les lieux signalés « non géocodé » ou « introuvable » : corriger le lieu dans `arbre.ged` (format `Commune, 59, Nord, France`) ou ajouter ses coordonnées dans `config.json`, clé `lieux_manuels`.
3. **`generer-vue.py`** : écrit `arbre.html` (arbre interactif, fiches, filtres) et `statistiques.html` (almanach). Lancé après la carte, l'almanach profite des coordonnées à jour.

Rendre compte à l'utilisateur : chiffres clés (personnes, générations, documents, pistes en attente), anomalies corrigées, lieux non placés. Les pages HTML s'ouvrent directement dans le navigateur, sans serveur.

Ces fichiers HTML contiennent tout l'arbre, vivants compris : ils sont ignorés par git et ne se publient pas tels quels (voir `export-prive`).
