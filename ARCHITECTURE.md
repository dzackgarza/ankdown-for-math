# Architecture: Ankdown for math

Inspected repository: `dzackgarza/ankdown-for-math`. Source revision: [`e6b0c42b6f6a87e5b307e7562be15185e155021f`](https://github.com/dzackgarza/ankdown-for-math/tree/e6b0c42b6f6a87e5b307e7562be15185e155021f). Inspection date: 2026-12-11.

Converts Markdown flashcard decks into Anki packages. The installed Cyclopts CLI delegates Markdown parsing to a Pandoc Lua filter, validates its JSON result, and packages HTML cards, local media, and mathematical rendering assets with genanki. A separate legacy delimiter-based compiler remains implemented in the tree.

GitHub identifies this repository as a fork of benwr/ankdown. setup.py retains the upstream project attribution. The legacy delimiter compiler is retained separately from the repository-maintained Cyclopts/Pandoc route; upstream-derived source and the current integration are both represented. No commit-by-commit authorship attribution is inferred.

This is a source-derived account of the implemented system. The source links are immutable. The model describes code structure and configured behavior; no application build, external service, or workload was executed for this documentation change.

## Navigation

- [Canonical LikeC4 model](docs/architecture/model.c4)
- [Generated diagrams and model navigation](docs/architecture/README.md)
- [Native JSON model](docs/architecture/model.json)
- [Tracked source ownership census](docs/architecture/source-files.csv)

## Entrypoints and composition

The installed command is `ankdown=ankdown.cli:app`. `build` accepts a Markdown file or recursively visits a directory, requires an output directory for multiple decks, calls Pandoc, and passes stdout to the package compiler. `compile` consumes the same JSON schema from stdin. [setup.py](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/setup.py); [ankdown/cli.py:build](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/cli.py); [ankdown/cli.py:compile](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/cli.py)

`ankdown/ankdown.py` also has an executable `main()` using docopt. Its delimiter-based parser can emit tab-separated text or packages. It is a coexisting legacy script, not the console entrypoint declared by setup.py. [ankdown/ankdown.py:main](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/ankdown.py); [setup.py](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/setup.py)

## Subsystems and responsibilities

| Model element | Responsibility and owned state | Implementation |
| --- | --- | --- |
| `project.pipeline` — Pandoc deck pipeline | Owns the current installed command and the JSON-to-package workflow. | [ankdown/cli.py](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/cli.py) |
| `project.pipeline.cli` — Command dispatch and deck iteration | Parses build/compile arguments, resolves renderer assets once per build, recursively enumerates Markdown decks, launches Pandoc and checks its exit status before packaging. | [ankdown/cli.py](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/cli.py) |
| `project.pipeline.extractor` — AST card and media extraction | Walks top-level ordered/bullet lists, turns the first block into a card front and remaining blocks into a back, extracts per-card and deck tags, rewrites local image names, converts math to HTML TeX delimiters, and emits the compiler JSON document. TikZ raw blocks are compiled to cached SVG media. State: Content-hashed TikZ SVGs under ankdown_media; temporary TeX/PDF compilation files in the process working directory. | [ankdown/ankdown.lua](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/ankdown.lua) |
| `project.pipeline.package` — Validated Anki package construction | Validates DeckInput, Card and RendererAssets, constructs a genanki model and deck, merges deck/card tags, uses each card's supplied GUID or derives one from its content, defines in each formula the macros it uses, stages mapped local media and the generated macro JavaScript, and writes an .apkg. State: Final .apkg is persistent; staging media files exist only within a temporary directory. | [ankdown/cli.py](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/cli.py) |
| `project.pipeline.renderer` — Card rendering and macro asset integration | Fetches or loads validated MathJax macro/stmaryrd assets and records them as protected Anki media. The HTML template runs no script, so Anki's own MathJax renders the cards; the CSS supplies card typography. | [ankdown/cli.py](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/cli.py); [ankdown/mathjax.html](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/mathjax.html); [ankdown/card.css](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/card.css) |
| `project.legacy` — Legacy delimiter compiler | Parses percent/dash-delimited fields, protects TeX spans while rendering Markdown through misaka, discovers HTML image/sound references, and writes tab-separated cards or genanki decks. It retains separate deck naming, media resolution and identifier logic. Ownership: Upstream-derived legacy implementation retained in the fork; local historical edits are not classified line by line. | [ankdown/ankdown.py](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/ankdown.py) |
| `project.engineering` — Packaging and regression fixtures | Declares the console command, Python package data and dependencies, and supplies tests for Pandoc extraction, card identifiers, media packaging and renderer fidelity. | [setup.py](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/setup.py); [tests/test_pipeline.py](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/tests/test_pipeline.py); [tests/test_card_ids.py](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/tests/test_card_ids.py) |

## Concrete execution and data flows

### Markdown to package

`build` loads renderer assets, chooses each input/output pair and runs `pandoc --lua-filter ankdown.lua ... -t plain`. The Lua callbacks emit JSON containing deck metadata, HTML card fields and media mappings, then exit. Python validates that document, constructs cards and temporary media, and calls genanki to write the selected output path. The Lua filter emits an optional card id; the current Python packager assigns note GUIDs from front/back content. [ankdown/cli.py:build](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/cli.py); [ankdown/ankdown.lua:Pandoc](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/ankdown.lua); [ankdown/cli.py:_compile_json](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/cli.py)

### Mathematical and image rendering

The filter rewrites local image filenames for Anki and records source-to-packaged-name mappings; remote HTTP images remain external references. It converts TeX math into delimiters for MathJax and renders TikZ blocks through pdflatex/pdf2svg. Packaging writes the macro JSON and stmaryrd script into `_ankdown_macros.js` as a record of the build inputs. Each formula carries the definitions of the macros it uses ([ankdown/inline_macros.py](ankdown/inline_macros.py)), and Anki's own MathJax renders it. [ankdown/ankdown.lua:media_filter](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/ankdown.lua); [ankdown/cli.py:_compile_json](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/cli.py); [ankdown/mathjax.html](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/mathjax.html)

### Legacy route

The executable legacy file uses docopt, creates a generator of delimiter-separated Card objects, renders Markdown via misaka, resolves local media references and dispatches to tab-separated text or genanki output. It does not call the current Lua filter or current Pydantic schema. [ankdown/ankdown.py:main](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/ankdown.py); [ankdown/ankdown.py:produce_cards](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/ankdown.py); [ankdown/ankdown.py:cards_to_apkg](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/ankdown.py)

## State, authorization, and process boundaries

This is a local batch converter. The entrypoints do not implement a server, account store or authorization layer. Their authority is the invoking process's filesystem and subprocess access: they read deck/media files, stage packaging assets, write outputs and invoke installed tools. Pandoc status is checked by Python; TikZ subprocesses are issued inside the Lua renderer. [ankdown/cli.py:build](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/cli.py); [ankdown/cli.py:_compile_json](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/cli.py); [ankdown/ankdown.lua:render_tikz](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/ankdown.lua)

Persistent state consists of requested output packages and the Lua renderer's `ankdown_media` SVG cache. Default renderer assets are fetched from pandoc-config's main branch each build, while the explicit renderer-assets option loads a local Pydantic-validated JSON bundle. These runtime references are configuration behavior; this architecture document's source links remain pinned to the inspected commit. [ankdown/ankdown.lua:render_tikz](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/ankdown.lua); [ankdown/cli.py:load_renderer_assets](https://github.com/dzackgarza/ankdown-for-math/blob/e6b0c42b6f6a87e5b307e7562be15185e155021f/ankdown/cli.py)

## External dependencies

| Boundary | Responsibility outside the repository | Interface |
| --- | --- | --- |
| Pandoc | Parses Markdown and hosts the repository Lua filter. | subprocess argv; stdout JSON |
| TeX and SVG tools | pdflatex compiles TikZ and pdf2svg converts the resulting PDF. | Lua os.execute; local files |
| pandoc-config assets | Provides the default macro JSON and stmaryrd JavaScript from the configured raw GitHub URLs; an explicit local renderer-assets JSON can replace the fetch. | HTTPS urllib requests |
| Anki and MathJax runtime | Imports generated packages and renders cards with the MathJax that each Anki client provides. | .apkg; HTML; JavaScript |

## Source coverage and exclusions

The inspected Git tree contains **26 tracked paths**. The CSV assigns **18 implementation, configuration, build, or test paths** to one primary model element each. Cross-cutting calls and shared state appear as relationships in the model. A primary owner is an indexing decision; it is not a claim that the file has only one responsibility. The census is a coverage check, not a claim that every source line was semantically read.

| Classification | Tracked paths |
| --- | ---: |
| authored-content | 5 |
| build-and-test | 12 |
| excluded | 3 |
| implementation | 6 |

### Explicit exclusions

| Tracked path or prefix group | Count | Reason |
| --- | ---: | --- |
| `AGENTS.md` | 1 | Repository prose, authored content, translation catalog, or asset; not executable architecture source |
| `LICENSE` | 1 | Repository prose, authored content, translation catalog, or asset; not executable architecture source |
| `README.md` | 1 | Repository prose, authored content, translation catalog, or asset; not executable architecture source |
| `tests/` | 5 | Authored deck/image fixtures are data consumed by pipeline tests; fixture HTML remains in the source census. |

All tracked paths were classified before exclusions were counted. Generated source used by the implementation remains in the CSV with a generated role; authored corpora and generated data records are represented by their producer/consumer subsystem rather than expanded into diagram nodes.

## Regenerating the views

The canonical artifact is `docs/architecture/model.c4`. LikeC4 1.61.1 creates the checked-in Markdown/Mermaid and JSON exports. Run from the repository root with Node.js 22.23.3 or newer:

```sh
npx --yes likec4@1.61.1 validate --max-warnings 0 docs/architecture
npx --yes likec4@1.61.1 export markdown docs/architecture
npx --yes likec4@1.61.1 export json --pretty --skip-layout -o docs/architecture/model.json docs/architecture
```

When implementation changes, update semantic responsibilities, source links and relationship evidence first; then regenerate both native exports and the source ownership census.
