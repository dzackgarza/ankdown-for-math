# Ankdown

[Architecture map](ARCHITECTURE.md) — implemented subsystems, runtime boundaries, and source-pinned diagrams.


A simple way to write Anki decks in Markdown using Pandoc.

## What This Is

Ankdown converts Markdown lists into Anki decks (`.apkg`). It uses **Pandoc** for semantic parsing, ensuring perfect LaTeX math support and robust Markdown handling.

## How to use it

### 1. Requirements
- **Pandoc**: Must be installed on your system.
- **Python 3**: With `genanki`, `cyclopts`, and `pydantic`.

### 2. Writing Cards
Cards are written as nested lists. The top-level item is the **Front**, and sub-items are the **Back**.

```markdown
---
title: "Sample Deck"
---

- **Euler's Identity**
    - $e^{i\pi} + 1 = 0$
    - This equation is remarkably beautiful.
- **Newton's Second Law**
    - $F = ma$
```

A card can supply a stable ID on its front div:

```markdown
-   ::: {card-id="euler-identity"}
    Euler's identity
    :::

    - $e^{i\pi} + 1 = 0$
```

The filter emits this value as the card's JSON `id` and removes the `card-id`
attribute from its rendered front. Package GUIDs depend on the rendered front and
back content; changing only the supplied ID keeps the same package GUID.

A tool that writes the JSON can set a card's `guid`. The package then uses it as
the note's GUID, so an edited card updates the existing note and keeps its review
history. To adopt this for a published deck, supply the GUID that the note already
has: a new GUID imports as a second note.

### 3. Compiling
Run the following command to generate your deck:

```bash
pandoc --lua-filter ankdown/ankdown.lua my_cards.md -t plain | ankdown compile --output my_deck.apkg
```

`compile` and `build` accept `--renderer-assets PATH` to use a prepared JSON
file with `macros` and `stmaryrd` fields. This keeps package rendering inputs
equal to an editor's installed inputs and allows compilation without network
access. A missing or invalid file stops the command. With this option omitted,
the command reads current renderer inputs from pandoc-config before compiling.
Every deck in a directory build uses the same loaded pair.

## Installing

1. Clone the repository.
2. Install dependencies: `pip install .` (or use a virtual environment).

## Features
- **Semantic Lists**: No custom separators (`%`, `---`) required.
- **Math Support**: Full Pandoc/LaTeX math integration. Each formula carries the
  definitions of the macros it uses, and the MathJax built into Anki renders it, so
  cards display offline and on desktop and mobile clients. MathJax keeps a definition
  for the rest of a review session, so a macro that redefines a standard command also
  affects cards of other decks in that session.
- **Validation**: Fail-early validation of card structure and fields.
- **Media**: Automated image inclusion from Markdown source.
