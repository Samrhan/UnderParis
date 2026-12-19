# Contributing to UnderParis

UnderParis is an approximate 3D map of the Paris underground built only from public data. Most altitudes are
estimates. Every value a public document actually writes makes the map more accurate. Data contributions are the
most useful kind.

## What helps most

- **Depths and altitudes** of tracks, platforms, halls and passages: long profiles, cross-sections, levels written
  on a drawing, depths given in a text ("the platforms are 25 m below the street").
- **Layouts of passenger spaces**: which corridor or stair leads to which platform, levels of halls and
  mezzanines.
- **Public documents that contain such values**: public inquiry files, project files (avant-projet, études
  d'impact, concertation), old technical journals (Le Génie civil, Revue générale des chemins de fer, etc.) and
  accessibility guides.

## How to submit

- **Open an issue.** Give the link to the document, the page, and what it says. This is enough: we turn it into
  facts.
- **Or open a pull request** that adds facts in the same format as the existing ones, as one JSON object per
  line in a `.jsonl` file under `data/interim/` (for example next to the files in
  `data/interim/document-reader/`). Each fact gives:
  - the source: its URL (add an entry to `SOURCES.yaml` if the document is new) and the `page`;
  - a `quote`: the exact words of the document, 12 words at most, in the language of the document;
  - the measured object (`entities`, `quantity`), the `value`, the `unit`, and the vertical datum (`reference`)
    as the document writes it.

Look at a few lines of `data/interim/document-reader/*.jsonl` before writing your own.

## Rules for content

- **Datum**: write NGF only if the document itself writes NGF. Never convert an old datum (for example the
  levels of the Compagnie du Métropolitain or of the Ville de Paris) to NGF yourself: record it as written.
- **Public documents only.** Link the document; do not attach it to the repository. Do not copy or trace plans
  or drawings.
- **Catacombs**: nothing about the non-public network of the former quarries. Only the public visitor route is
  mapped.
- **Measured is not written** (decision D-015): a value measured on a scaled drawing is not a written level.
  Mark it as measured, with its uncertainty. Estimates stay labelled as estimates.
- **OpenStreetMap**: fix mistakes in OpenStreetMap itself, not here. The next export picks up the fix.

## Before opening a pull request

```sh
uv sync
uv run python -m pipeline.checks            # realism checks: 0 violations expected
uv run pytest tests -q                      # all tests must pass; never weaken or delete a test
uv run python -m pipeline.publication verify  # what may be published: 0 problems expected
```

If you change the map (`viewer/`), also run `npm run captures` in `viewer/` (0 errors expected).

## Licensing

- Code and text are under the **Apache License 2.0** ([LICENSE](LICENSE), [NOTICE](NOTICE)).
- Data is published under the **Open Database License (ODbL) 1.0**, like OpenStreetMap, from which much of it
  derives. See [DATA_LICENSES.md](DATA_LICENSES.md).
- By contributing, you confirm that you have the right to submit your contribution under these licenses.

---

## Contribuer (en français)

Les contributions les plus utiles sont des valeurs publiées : profondeurs et altitudes des voies, quais et
couloirs, dispositions des espaces voyageurs. On les trouve dans les enquêtes publiques, les dossiers de projet,
les anciennes revues techniques et les guides d'accessibilité. Ouvrez une issue avec le lien du document et la
page, ou une pull request qui ajoute des faits au format ci-dessus : source, page, citation exacte de 12 mots au
plus, objet, valeur, unité et repère d'altitude. N'écrivez NGF que si le document l'écrit, ne convertissez jamais
un ancien repère. Documents déjà publics seulement : mettez un lien, sans joindre le document ni recopier de plan.
Rien sur le réseau non public des carrières, seulement le parcours public des Catacombes. Les corrections
d'OpenStreetMap se font dans OpenStreetMap. Licences : code et textes sous Apache 2.0, données sous ODbL 1.0.
