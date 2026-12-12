# Audit de publication (2026-12-12)

Avant le premier push public, un Vérificateur en contexte neuf a contrôlé les fichiers suivis par git (375 fichiers,
84 Mo) contre les règles de D-018. Le rapport complet citait, pour les signaler, les passages à retirer : il reste
hors dépôt. Ce résumé dit ce qui a été trouvé et ce qui a été fait.

## Défauts bloquants relevés, et leur traitement

| # | Constat | Traitement |
|---|---|---|
| B1 | Le registre des sources décrivait ce que montrait un plan consulté en lecture privée (champs `usage` et `note`) | reformulé en termes neutres dans le registre d'origine ; `SOURCES.yaml` et `data/canonical/sources.parquet` régénérés |
| B2 | Plusieurs textes (rapport final, journal, décisions, licences, rapport du Topologue) nommaient les objets déduits de cette lecture | reformulés : « un plan sous droits a été consulté en lecture seule ; ce qui en avait été déduit a été retiré » |
| B3 | Les totaux du Topologue comptaient encore les éléments retirés | recalculés : 6 éléments supposés, 500 m |
| B4 | Les captures avaient été rendues avant le retrait | export de la carte et captures refaits après la régénération |
| B5 | L'identité git par défaut aurait publié le nom de la machine | commit publié sous l'adresse noreply de GitHub |
| B6 | L'historique de travail portait les objets retirés | un seul commit publié ; historique complet gardé en local |

Le contrôle automatique (`uv run python -m pipeline.publication verifier`) a été étendu aux angles morts signalés :
textes, registre des sources, fraîcheur des captures, export non filtré, adresses de machine.

## Points laissés en l'état, en connaissance de cause

- `reports/audit.md` donne les métadonnées du fichier consulté en privé (taille, nombre de pages), pas son contenu.
- Les rapports de vérification citent jusqu'à 258 caractères d'un document pour justifier un verdict : citations
  courtes et sourcées.
- Les fiches `data/interim/sources/ods_meta/` reprennent les descriptions des portails de données ouvertes (Licence
  Ouverte, ODbL).
- Carrières : Licence Ouverte selon l'IGN ; le même jeu existe en ODbL sur le portail de la Ville (D-016).
- `data/interim/constraints.parquet` et `data/canonical/constraints.parquet` sont identiques : le second est la copie
  publiée du premier.

## Trouvé conforme

- Rien de `data/raw/` ni de `data/private/` n'est suivi par git ; aucun PDF, aucune image de page, aucun texte intégral.
- 2 247 citations dans les lots, 88 caractères au plus ; 776 phrases de Wikipédia, chacune avec son adresse.
- Lectures de planches (`data/interim/agy/journal.jsonl`) : ouvrages du domaine public et un avis public ; pas de
  retranscription de pages sous droits.
- Aucun chemin de machine, adresse personnelle, clé ni jeton dans les fichiers suivis.
- `LICENSE` est le texte officiel d'Apache 2.0 ; aucune phrase ne place les données sous Apache.
