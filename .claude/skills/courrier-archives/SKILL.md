---
name: courrier-archives
description: Rédiger une demande d'acte ou de recherche à une mairie ou à un service d'archives quand l'acte n'est pas en ligne (registre récent, lacunaire, abîmé, fonds non numérisé, archives étrangères). Utiliser quand l'utilisateur dit « écris à la mairie », « demande l'acte », « le registre n'est pas en ligne », « prépare un courrier aux archives », ou quand une recherche aboutit à un registre non numérisé.
---

# Courrier aux archives ou à la mairie

## 1. À qui écrire

| Situation | Destinataire |
|---|---|
| Acte d'état civil récent (en général moins de 100 ans), pas encore versé | **Mairie** de la commune où l'acte a été dressé, service de l'état civil |
| Registre ancien non numérisé, lacunaire, abîmé ; fonds notariaux, militaires (registres matricules), hospitaliers | **Archives départementales** (salle de lecture ou service des recherches par correspondance) |
| Grande ville avec archives municipales | **Archives municipales** (registres anciens, recensements, plans) |
| Acte dressé à l'étranger | Archives de l'État ou de la province concernée ; pour un Français né à l'étranger, service central d'état civil |

Vérifier d'abord sur le site du destinataire s'il existe un formulaire en ligne : beaucoup de mairies passent par la demande d'acte en ligne de service-public.fr pour les actes récents.

## 2. Qui peut obtenir quoi (actes récents)

- **Acte de décès** : copie délivrable à toute personne.
- **Acte de naissance ou de mariage de plus de 75 ans** : librement communicable, à toute personne.
- **Acte de naissance ou de mariage de moins de 75 ans** : la copie intégrale et l'extrait avec filiation ne sont délivrés qu'à la personne concernée, à son conjoint, à ses ascendants ou descendants, à son représentant légal (et à quelques professions habilitées). Un descendant doit **prouver sa filiation** : joindre la copie de ses propres actes ou du livret de famille établissant la chaîne jusqu'à la personne (un acte par génération) ainsi qu'une pièce d'identité.
- L'extrait sans filiation est délivrable à tous, mais il ne donne pas les parents : inutile en généalogie.

Ces règles sont à revérifier sur service-public.fr avant l'envoi (elles évoluent).

## 3. Ce qu'il faut demander

- Toujours la **copie intégrale avec toutes les mentions marginales** (reconnaissance, légitimation, adoption, mariage, divorce, décès).
- Un acte par numéro dans la lettre, avec tout ce qu'on sait : nom et prénoms, date (ou fourchette), commune, numéro de l'acte et table décennale où il a été repéré, noms des parents.
- Préciser ce qu'on cherche à établir (« le nom du déclarant », « les mentions marginales ») : l'agent trouve plus vite.
- Pour une recherche aux archives : cote du registre, années et ce qu'on a déjà vérifié (tables, registres voisins) pour éviter un travail en double.

## 4. Modèle de lettre

Rédiger en HTML imprimable (A4) dans `courriers/AAAA-MM-JJ_demande-<objet>_<destinataire>.html` (dossier ignoré par git). Les champs que l'utilisateur doit compléter sont surlignés et entre crochets.

```
[Prénom NOM]
[Adresse]
[Code postal, ville]
[Téléphone / adresse e-mail]

                                   Mairie de [Commune]
                                   Service de l'état civil
                                   [Adresse à vérifier]

                                   [Ville], le [date]

Objet : demande de copie intégrale d'un acte de [naissance / mariage / décès] ([année])

Madame, Monsieur,

Dans le cadre de recherches sur l'histoire de ma famille, je vous serais reconnaissant de bien vouloir me délivrer une copie intégrale, avec toutes ses mentions marginales, de l'acte suivant :

  1. [Prénoms NOM], [mon arrière-grand-père]
     acte du [date] (ou : entre [année] et [année]), [repéré à la table décennale AAAA-AAAA sous le numéro n],
     fils de [père] et de [mère].

[Si l'acte a moins de 75 ans :] Je suis son [arrière-petit-fils] : vous trouverez ci-joint les copies des actes qui établissent ma filiation, ainsi que la copie de ma pièce d'identité.
[Si l'acte a plus de 75 ans :] Cet acte a plus de 75 ans : il est donc librement communicable.

Je souhaite en particulier connaître [le nom du déclarant / les mentions marginales].

Je vous remercie de bien vouloir m'adresser cette copie à l'adresse indiquée ci-dessus. Vous trouverez ci-joint une enveloppe timbrée à mon nom pour la réponse.

Je vous prie d'agréer, Madame, Monsieur, l'expression de mes salutations distinguées.

                                   [Prénom NOM]
                                   [Signature]

Pièces jointes : enveloppe timbrée ; [copies des actes de filiation ; pièce d'identité].
```

## 5. Après l'envoi

- Noter la demande dans `SOURCES.md` (section « Actes à demander ») et dans la liste de tâches, avec la date d'envoi.
- À réception : traiter l'acte comme un acte trouvé (skill `chercher-acte` : capture dans `documents/`, source, transcription).
- L'agent rédige, l'utilisateur relit, signe et envoie : jamais d'envoi automatique, jamais de données personnelles inventées (adresse, téléphone).
