---
name: trier-cousinages
description: Trier les propositions « Trouver des cousins » (ou tout rapprochement automatique d'arbres) contre arbre.ged, relire à la main les cas incertains et produire un rapport de validation COUSINAGES_VALIDATION.md. Utiliser quand l'utilisateur dit « trie les cousinages », « valide les propositions Geneanet », « j'ai 300 cousinages à vérifier », ou fournit un export ou une liste de rapprochements.
---

# Trier les cousinages

Les sites de généalogie proposent des rapprochements « votre ancêtre X = la personne Y de l'arbre Z ». Beaucoup sont justes, certains confondent des homonymes. Le but : un rapport que l'utilisateur relit, puis valide ou rejette **lui-même** sur le site.

**Règle absolue : aucune action sur le site tiers.** Ne jamais cliquer « valider », « rejeter », ni envoyer de message à la place de l'utilisateur. On lit, on compare, on rédige ; l'utilisateur agit.

## 1. Collecter

- Récupérer la liste des propositions (export, copie de la page, captures) : pour chacune, l'ancêtre de l'arbre (identifiant ou Sosa), l'arbre proposé, l'**URL de la fiche** chez le membre et ce qu'elle dit (dates, lieux, conjoint, parents).
- Garder les données brutes hors du dépôt (le dossier `cousins/` est ignoré par git) : elles contiennent souvent des personnes vivantes.

## 2. Tri automatique contre arbre.ged

Pour chaque proposition, comparer avec la personne de `arbre.ged` :

| Critère | Concorde | Écart |
|---|---|---|
| Prénoms | identiques ou inclus l'un dans l'autre | aucun prénom significatif commun (Marie, Joseph, Jean, Baptiste ne comptent pas seuls) |
| Nom | même nom, variante de graphie | autre nom |
| Naissance | ±3 ans (±20 si l'une des dates est approchée) | au-delà |
| Conjoint | même prénom (le nom varie souvent) | autre conjoint, sans second mariage connu |
| Parents, lieu | mêmes | autres |

Classer en trois piles : **à valider** (tout concorde), **à rejeter** (écart net : autre conjoint, autres parents, génération différente), **incertain** (données manquantes ou un seul écart).

## 3. Relecture à la main des incertains

Ouvrir chaque fiche incertaine : parents, conjoints, enfants, dates. Écrire en une phrase la raison de la décision (« relu à la main : autre personne, née à … en …, mariée à … »). Penser aux homonymes de génération (le fils qui porte le nom du père).

## 4. Rapport COUSINAGES_VALIDATION.md

Structure :

```markdown
# Cousinages : valider ou rejeter

Établi le AAAA-MM-JJ. Tri automatique de chaque proposition contre arbre.ged, puis relecture à la main des N cas incertains. Aucune action n'a été faite sur le site.

Bilan : N propositions : **A à valider**, **R à rejeter**, **X sans donnée exploitable**.

## Écarts à vérifier dans notre arbre
- [ ] Sosa n Prénom NOM : ce que disent plusieurs arbres concordants, ce que dit notre arbre, l'acte à relire.

## À rejeter (R)
| Sosa | Notre ancêtre | Arbre | Chez le membre | Raison |

## Sans donnée exploitable (X)

## À valider (A)
| Sosa | Notre ancêtre | Arbre | Chez le membre |
```

Chaque arbre est un lien vers l'URL exacte de la fiche.

## 5. Suites

- « Écarts à vérifier » : ce sont des pistes contre notre arbre ; les traiter avec `chercher-acte`, jamais en corrigeant l'arbre sur la foi d'un autre arbre.
- Cousinages validés par l'utilisateur : ils peuvent être reportés dans `geneanet.json` (clé `cousinages`), que `generer-vue.py` affiche sur la fiche (« Même personne dans N arbres »).
- Les propriétaires d'arbres concordants sont de bons correspondants : proposer un brouillon de message (jamais envoyé par l'agent).
