---
name: courrier-archives
description: Rédiger une demande d'acte ou de recherche à une mairie ou à un service d'archives quand l'acte n'est pas en ligne (registre récent, lacunaire, abîmé, fonds non numérisé, archives étrangères). Utiliser quand l'utilisateur dit « écris à la mairie », « demande l'acte », « le registre n'est pas en ligne », « prépare un courrier aux archives », ou quand une recherche aboutit à un registre non numérisé.
---

# Courrier aux archives ou à la mairie

## 1. À qui écrire

| Situation | Destinataire |
|---|---|
| Acte d'état civil récent, pas encore en ligne | **Mairie** de la commune où l'acte a été dressé, service de l'état civil |
| Registre ancien non numérisé, lacunaire, abîmé ; fonds notariaux, militaires (registres matricules), hospitaliers | **Archives départementales** (salle de lecture ou service des recherches par correspondance) |
| Grande ville avec archives municipales | **Archives municipales** (registres anciens, recensements, plans) |
| Acte dressé à l'étranger | Archives de l'État ou de la province concernée |

Vérifier d'abord sur le site du destinataire s'il existe un formulaire de demande en ligne.

## 2. Qui peut obtenir quoi, selon le type d'acte

Règles relevées sur service-public.gouv.fr. Avant l'envoi, les revérifier sur ces pages ; pour le texte exact, voir Légifrance (Code du patrimoine, art. L213-2).

### Naissance ([F1427](https://www.service-public.gouv.fr/particuliers/vosdroits/F1427))

- **Copie intégrale et extrait avec filiation, à tout moment** : la personne concernée (si elle est majeure) ou son représentant légal, son conjoint ou partenaire de PACS, ses ascendants, ses descendants et les professionnels autorisés par la loi.
- **Toute autre personne** attend 75 ans après l'acte, ou 25 ans après le décès si ce délai est plus court. Si l'acte concerne un mineur, le délai est de 100 ans, ou 25 ans après le décès si ce délai est plus court.
- **Extrait sans filiation** : délivré à toute personne, sans justification. Il ne donne pas les parents, donc il sert peu en généalogie.

### Mariage ([F1432](https://www.service-public.gouv.fr/particuliers/vosdroits/F1432))

- Mêmes règles que pour la naissance.
- Par courrier, la demande de l'acte d'une autre personne doit être accompagnée de la copie de sa pièce d'identité et d'un justificatif de filiation directe (copie de son acte de naissance, livret de famille…).

### Décès ([F1444](https://www.service-public.gouv.fr/particuliers/vosdroits/F1444))

- Toute personne peut le demander à la mairie, sans justification ni pièce d'identité.

### En pratique pour une recherche généalogique

- Pour ses **ancêtres en ligne directe**, un descendant écrit directement à la mairie, en joignant la chaîne de filiation : son propre acte de naissance et ceux des générations intermédiaires, ou le livret de famille.
- Pour un **collatéral** (oncle, tante, cousin), il faut attendre l'expiration des délais.
- Les registres en ligne s'arrêtent en général là où commencent les délais de 75 ou 100 ans : c'est pour la période qui suit qu'on écrit à la mairie.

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

[Ancêtre en ligne directe, acte de naissance ou de mariage encore dans les délais :] Je suis son [arrière-petit-fils] : vous trouverez ci-joint la copie de ma pièce d'identité et les copies des actes qui établissent ma filiation directe jusqu'à lui ([mon acte de naissance, celui de mon père…] / [livret de famille]).
[Acte de décès : aucune pièce à joindre.]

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
