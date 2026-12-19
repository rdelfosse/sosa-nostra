---
name: verifier-piste-geneanet
description: Exploiter une piste trouvée dans un arbre en ligne (Geneanet ou autre) sans la confondre avec un fait. Relever toute la fiche avec son URL exacte, l'ajouter à l'arbre marquée « En attente de vérification (Geneanet) », puis la confirmer ou la réfuter sur l'acte original. Utiliser quand l'utilisateur colle un lien d'arbre en ligne, dit « regarde sur Geneanet », « j'ai trouvé ses parents dans un arbre », « vérifie cette piste ».
---

# Vérifier une piste d'arbre en ligne

Un arbre en ligne est une **piste**, jamais une preuve : il recopie souvent d'autres arbres, avec leurs erreurs. Il fait gagner un temps précieux pour savoir **où** chercher l'acte.

## 1. Ouvrir la fiche complète et garder l'URL

- Ouvrir la page complète de la personne (sur Geneanet, la vue « fiche » de l'arbre du membre), pas seulement le résultat de recherche.
- Copier l'**URL exacte** de la fiche. Elle ira dans `arbre.ged` (source dédiée, avec l'URL dans `PAGE`) et dans `SOURCES.md`.
- Si la page refuse une lecture automatique (403, connexion requise), la lire dans le navigateur ou demander une capture à l'utilisateur. Ne jamais se connecter au compte de l'utilisateur sans son accord.

## 2. Tout relever, pas seulement ce qu'on cherchait

Sur la fiche : parents, grands-parents, union(s) avec dates et lieux, enfants, frères et sœurs, sans oublier **les sources citées par le membre** (cote, relevé, « acte vu »). Noter aussi le nom de l'arbre et de son propriétaire : on pourra lui écrire.

## 3. Ajouter à l'arbre, marqué comme piste

Ce qui n'est pas confirmé par un acte entre dans `arbre.ged` avec la note exacte :

```
1 NOTE En attente de vérification (Geneanet) : parents relevés dans l'arbre <nom-de-l-arbre> (<URL exacte de la fiche>), qui cite « <source donnée par le membre> ». Non confirmé par un acte.
```

Cette mention est comptée par `verifier-arbre.py` (« Sosa en attente Geneanet ») et conservée par l'export filtré, pour que personne ne la prenne pour un fait. Variante : garder les pistes hors de l'arbre dans `geneanet.json` (clé `pistes`) ; `generer-vue.py` les affiche alors en cartes hachurées, masquables par le bouton « Pistes ».

## 4. Confirmer ou réfuter sur l'acte

- Chercher l'acte avec le skill `chercher-acte`, guidé par les dates et lieux de la piste.
- **Confirmé** : retirer « En attente de vérification », ajouter la source d'archives (cote, vue, capture). Garder l'URL de l'arbre en ligne en note (« d'après l'arbre X, confirmé par l'acte n°… »).
- **Réfuté** : corriger l'arbre et écrire la correction (`Correction (acte n°…, vue …) : … et non …`). Si la piste était fausse, retirer les personnes ajoutées sur sa seule foi.
- **Introuvable** (registre lacunaire, non en ligne) : laisser la mention « en attente », noter la recherche négative dans `SOURCES.md`, envisager un courrier (`courrier-archives`).

## Pièges des homonymes

- **Même nom, autre personne** : dans un même village, plusieurs « Jean » du même nom à quelques années d'écart. Comparer l'année de naissance (±3 ans au plus pour une date exacte), le conjoint et les parents, pas seulement le nom.
- **Le témoin fils d'un « feu »** : « Jean X, fils de feu Jean X » est un homonyme de la génération suivante. Un arbre en ligne fusionne souvent le père et le fils.
- **Conjoint « reconnu » par le seul prénom** : les noms de famille varient d'un arbre à l'autre (graphie, nom d'usage). Croiser au moins deux éléments (prénom et année, ou prénom et parents).
- **Concordance de plusieurs arbres** : elle ne vaut pas preuve si tous recopient le même arbre source.

## Personnes récentes

On peut chercher dans les arbres publics des personnes nées récemment (les sites masquent déjà les vivants), mais rien de récent n'entre dans l'arbre comme fait sans acte, et les personnes vivantes y portent `1 RESN privacy`.
