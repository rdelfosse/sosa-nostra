---
name: export-prive
description: Produire un GEDCOM filtré (personnes vivantes, actes récents, adresses, notes personnelles et images retirés) avant tout partage de l'arbre (Geneanet, cousin, logiciel tiers), puis relire le rapport. Utiliser quand l'utilisateur dit « exporte l'arbre », « je veux mettre mon arbre sur Geneanet », « envoie l'arbre à un cousin », « partage le GEDCOM ».
---

# Export filtré avant partage

`arbre.ged` est le fichier de travail : il contient des personnes vivantes, des adresses, des notes de famille. **Il ne se partage jamais tel quel.** On partage `export/arbre_geneanet_filtre.ged`, après relecture du rapport.

## 1. Préparer

- Vérifier que l'arbre est sain : `python verifier-arbre.py` (0 anomalie).
- Vérifier que chaque personne vivante porte `1 RESN privacy` dans `arbre.ged`.
- Relire les seuils dans `config.json`, clé `export` :
  - `seuil_naissance` (1926 par défaut) : personnes nées ou estimées nées à partir de cette année : retirées ;
  - `seuil_notes` (1870) : notes retirées pour les personnes nées à partir de cette année ;
  - `seuil_adresses` (1850) : domiciles et adresses retirés ;
  - `mots_prives` : mots qui font retirer toute note qui les contient (prénoms des vivants, surnoms, noms de lieux-dits sensibles).

## 2. Lancer

```
python export/export_geneanet.py            # arbre du dossier du dépôt
python export/export_geneanet.py exemple    # arbre d'exemple
```

Le script ne modifie pas `arbre.ged`. Il écrit `export/arbre_geneanet_filtre.ged` et `export/RAPPORT_export.md` dans le dossier de l'arbre (tous deux ignorés par git).

Ce qu'il fait :
- retire les personnes `RESN`, les personnes nées (ou estimées nées d'après leurs proches) après le seuil, les personnes nées depuis 1900 sans décès connu ;
- garde la lignée directe de la racine, réduite au nom, au sexe et aux liens, marquée `RESN privacy` ;
- retire images, notes récentes ou citant une personne vivante, sources dont le titre date de 1920 ou après, adresses ;
- garde les notes « En attente de vérification (Geneanet) », pour que les pistes restent signalées comme telles.

## 3. Relire le rapport (obligatoire)

Dans `RAPPORT_export.md` :
- **« Personnes exportées nées 1900-1925 (à relire) »** : pour chacune, vérifier qu'elle est bien décédée et que rien de sensible ne subsiste (cause de décès, divorce, filiation délicate) ;
- **« Personnes retirées sans date propre »** : leur année a été estimée par les proches ; vérifier qu'aucune personne ancienne n'a été retirée à tort, ni l'inverse.

Puis ouvrir le GEDCOM filtré et chercher : les prénoms des vivants, les années récentes, « adopt », « divorc », « naturel », « reconn » et tout sujet que la famille considère comme privé. Adoption, filiation incertaine, divorce, enfant né hors mariage : même anciens, ces faits peuvent toucher des vivants ; en parler à l'utilisateur avant de les publier.

## 4. Partager

Ne partager que le fichier filtré, une fois l'accord explicite de l'utilisateur obtenu. L'agent ne publie rien lui-même sur un site tiers.
