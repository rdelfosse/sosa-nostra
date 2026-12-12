---
name: chercher-acte
description: Chercher un acte (naissance, baptême, mariage, décès, inhumation) dans les archives départementales en ligne, le transcrire, l'archiver dans documents/ et l'inscrire dans arbre.ged avec sa source. Utiliser quand l'utilisateur dit « cherche l'acte de… », « trouve le mariage de… », « qui sont les parents de… », « vérifie la naissance de… », ou quand une piste doit être confirmée sur un registre.
---

# Chercher un acte

Règle d'or : **pas de fait sans acte**. Une date, un lieu ou un lien de parenté n'entre dans `arbre.ged` comme fait établi que si un acte original a été lu (ou un relevé officiel, cité comme tel). Tout le reste est une piste, marquée comme telle.

## 1. Préparer la recherche

- Relire la fiche de la personne dans `arbre.ged` : ce qu'on sait, d'où on le sait, les notes.
- Relire `SOURCES.md` (section « Recherches négatives ») pour ne pas refaire une recherche déjà faite.
- Déterminer la commune, la période (fourchette d'années) et le type d'acte. Un mariage se cherche dans la commune de l'épouse en priorité ; un décès, dans la commune du dernier domicile connu.

## 2. Tables d'abord, registres ensuite

1. **Tables décennales** (à partir de 1793 ; 1802 dans certains départements) : elles donnent la date exacte et évitent de feuilleter dix ans de registres. Avant la Révolution, chercher une table alphabétique en tête ou en fin de registre paroissial ; sinon, feuilleter année par année.
2. **Registre** de l'année trouvée : ouvrir la vue, lire l'acte en entier, y compris les mentions marginales (reconnaissance, divorce, décès).
3. Calendrier républicain (1793-1805) : convertir la date (« 12 brumaire an X » = 3 novembre 1801) et garder la forme originale dans la note.
4. Si la page ne se charge pas par une requête web (site protégé, visionneuse en JavaScript), utiliser le navigateur ; si rien ne marche, demander à l'utilisateur une capture d'écran de la vue.

## 3. Noter la référence exacte

Pour chaque acte : **cote** du registre, **numéro de vue** (« 48/310 »), **numéro de l'acte**, **lien direct** vers la vue (pas vers le formulaire de recherche). Sans ces trois éléments, personne ne pourra retrouver l'acte.

## 4. Archiver la capture

- Enregistrer la capture dans `documents/`, tout de suite, sans attendre qu'on le demande (une capture qui reste dans un dossier temporaire est perdue).
- Nom : `AAAA-MM-JJ_type_NOM-Prenom_Commune.png` (date de l'acte ; type = naissance, bapteme, mariage, deces, inhumation, table-mariages…). Pour un mariage : `AAAA-MM-JJ_mariage_NOM1-NOM2_Commune.png`. Plusieurs vues : suffixe `_1`, `_2`.

## 5. Inscrire dans arbre.ged

Format des lieux : `Commune, 59, Nord, France` (le numéro de département sert au géocodage de la carte) ou `Commune, Province, Pays` hors de France.

```
1 BIRT
2 DATE 17 APR 1832
2 PLAC Vauxmolin, 59, Nord, France
2 SOUR @S2@
3 PAGE acte n° 21, vue 48
2 OBJE
3 FILE documents/1832-04-17_naissance_BRAQUEVAL-Pierre-Joseph_Vauxmolin.png
3 FORM png
3 TITL Naissance de Pierre Joseph BRAQUEVAL, Vauxmolin, 1832
2 NOTE Transcription : … (déclarant, témoins, âges, métiers, domiciles)
```

- Une source (`0 @Sn@ SOUR`) par registre : `TITL` (commune, type, années), `AUTH` (service d'archives), `PUBL` (cote). La vue et le numéro d'acte vont dans `PAGE`.
- Transcrire dans la note tout ce que l'acte apporte : parents, âges, métiers, domiciles, témoins et leur lien avec les parties. Les témoins nourrissent la vue « Entourage » et ouvrent souvent de nouvelles pistes.
- Si l'acte confirme une piste, retirer la mention « En attente de vérification (Geneanet) » et le dire dans la note.
- Si l'acte **contredit** l'arbre, ne rien écraser en silence : corriger, puis écrire dans une note `Correction (acte n°…, vue …) : … et non …`.
- Créer les nouvelles personnes nommées dans l'acte (parents, fratrie) avec des liens FAMC/FAMS symétriques.

## 6. Tenir SOURCES.md

Ajouter une ligne dans `SOURCES.md` **même quand on ne trouve rien** :
- section « Actes trouvés » : acte, registre (cote), vue, lien direct, capture ;
- section « Pages repérées, pas encore exploitées » : ce qui servira plus tard ;
- section « Recherches négatives » : registres et pages parcourus sans résultat, pour ne pas les refaire ;
- section « Actes à demander » : acte non en ligne (voir le skill `courrier-archives`).

## 7. Vérifier

Lancer le skill `regenerer-vues` (au minimum `python verifier-arbre.py`) : 0 anomalie, 0 document manquant.

## Pièges

- Homonymes : même prénom et même nom dans le même village, parfois à une génération d'écart. Contrôler l'âge, les parents et le conjoint avant de rattacher un acte.
- Un témoin « fils de feu X » n'est pas X : c'est souvent un homonyme de la génération suivante.
- Âges au décès ou au mariage : souvent approximatifs. Une naissance déduite d'un âge s'écrit `ABT`.
- Prénoms d'usage ≠ prénoms de baptême : garder les deux (`2 TYPE aka` pour le nom d'usage).
