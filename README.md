# Galley

Galley turns a plain-text manuscript into a typeset PDF: justified paragraphs, footnotes, tables, contents, an index, fillable forms, and sheets that fold into a booklet.

[Try it in your browser](https://onenoted.github.io/blood-galley/) · [Documentation](docs/reference.md) · [Releases](https://github.com/OneNoted/blood-galley/releases) · [![CI](https://github.com/OneNoted/blood-galley/actions/workflows/ci.yml/badge.svg)](https://github.com/OneNoted/blood-galley/actions/workflows/ci.yml)

[![A manuscript about five loaves of bread on the left and the finished PDF page on the right, with the line being edited marked on both sides](docs/workbench.webp)](https://onenoted.github.io/blood-galley/)

## What you can do with it

- **Set a report or a book.** Two header lines choose the paper and the style. Page numbers, running titles, contents and bookmarks follow. See [Books and booklets](docs/books-and-booklets.md).
- **Point to other pages.** Write `[[quay]]` and get the page number of that heading, or `[^posts]` for a footnote. An index needs only a list of its subjects. See [Notes, page references and an index](docs/notes-and-references.md).
- **Print a booklet.** `galley impose story.gal` pairs the pages so that a printed stack folds into order.
- **Make a form.** `@field date Date and observer` is a field in the PDF and a line to write on when printed. See [Forms](docs/forms.md).
- **Find mistakes before the printer does.** `galley check --strict` names the line, and `galley build --proof` marks up the pages. See [Proofs and checks](docs/proofs-and-checks.md).
- **Use it in a program.** The same code is a Blood package and a WebAssembly file with three calls. See [Use Galley from a program](docs/library.md).

## Install

**In the browser:** nothing to install, [open the page](https://onenoted.github.io/blood-galley/). Your text stays on your machine.

**As a program:** take the archive for your system from the [latest release](https://github.com/OneNoted/blood-galley/releases/latest): `galley-linux-x86_64.tar.gz`, `galley-linux-arm64.tar.gz` or `galley-macos-arm64.tar.gz`. The program inside is `galley/galley`, and it needs nothing else.

**From source:** install [Blood](https://blood-lang.org) and Clang, then build.

```sh
curl -fsSLO https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh && sh install.sh
export PATH="$HOME/.blood/bin:$PATH"

git clone https://github.com/OneNoted/blood-galley
cd blood-galley
blood pkg update
mkdir -p build
blood build -o build/galley
export PATH="$PWD/build:$PATH"
```

## A first session

Save this as `walk.gal`.

```text
@paper a5
@notes foot

# A walk to the quay

From the bridge, look for a pair of white posts.[^posts] The way back is on page [[path]].

---
@label path
## The towpath

Follow the river to the bridge.

@note posts They once marked the ferry landing.
```

```sh
$ galley build walk.gal
walk.pdf: 2 pages
```

Change `[[path]]` to `[[paht]]` and it tells you where to look.

```sh
$ galley check walk.gal
walk.gal:6: unknown page label paht
```

[The Dawn Count](examples/dawn.gal) is a larger example, a twelve-page workbook with tables, a chart, footnotes and fourteen form fields.

```sh
$ galley build examples/dawn.gal dawn.pdf
dawn.pdf: 12 pages
$ galley impose examples/dawn.gal --signature 12 --plan
pages=12 sheets=3 signatures=1 padding=0 stock=840x595pt
1 signature=1 depth=0 front=12|1 back=2b|11
2 signature=1 depth=1 front=10|3 back=4b|9
3 signature=1 depth=2 front=8|5 back=6|7
```

There are more manuscripts in [examples](examples/): a short story, an auction catalogue, a handbill, a guide with an index.

## How it works

The parser groups the text into blocks. Each paragraph is broken into lines by comparing all possible breaks for the most even spacing. Then the lines fill pages, and since page references change the text they stand in, the whole is set again until the numbers hold still.

| Folder | Contents |
| --- | --- |
| [`galley/`](galley/) | The library: `manuscript` parses, `text` measures and breaks lines, `layout` fills pages, `editions` writes PDFs, `truetype` reads and cuts fonts, `review` answers questions about the layout |
| [`cli/`](cli/) | The command line, derived from one enum |
| [`wasm/`](wasm/) | The WebAssembly library and its JavaScript module |
| [`site/`](site/) | The web page, which reads the finished PDF back and draws it |

If you read [Blood](https://blood-lang.org), the library may be interesting because it is pure. A function that uses files, the network or the clock has to say so with `needs`, and no function in `galley/` does, so the program and the web page share every line of it. Blocks are an enum that carries its rows, bars or field, the commands of a manuscript are enums that read their own names, errors carry the line of the manuscript, and property tests check the line breaker against every possible set of breaks. `mise run check`, `test` and `site` run what CI runs.

## Limits

- No bold or italic inside a paragraph, and no pictures.
- One design in two styles, on A4, A5 or Letter.
- It hyphenates only the words you list, and doesn't kern.
- The built-in fonts cover Western Europe. Other alphabets need a [TrueType font](docs/fonts.md), and scripts that join letters or run from right to left don't work.
- Blood is pre-alpha and changes often. Look at a proof before you print a stack.

## More

[Soundloom](https://github.com/OneNoted/blood-soundloom) also starts from a text file, but the result is audio. [Quarry](https://github.com/OneNoted/blood-quarry) runs SQL on CSV files, for the numbers in your tables. Both belong to a [collection of programs in Blood](https://github.com/OneNoted/blood-transfusions-boogaloo).
