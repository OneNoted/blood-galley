# Galley

Typeset a manuscript and produce paginated, searchable PDF documents using Blood.

[Manuscript syntax and command reference](docs/reference.md)

## Build

Install the [Blood](https://blood-lang.org) compiler, Clang and [mise](https://mise.jdx.dev/).

```sh
mise run build
mise run test
build/galley --help
```

## Try a complete publication

[The Dawn Count](examples/dawn.gal) is a twelve-page A5 workbook. It combines a linked guide, worked tables, a chart, footnotes and two reusable observation cards. The first PDF has 14 fillable fields. The second pairs the pages for duplex printing on three A4 sheets. The final command produces two loose cards.

```sh
build/galley check examples/dawn.gal --strict
build/galley build examples/dawn.gal dawn.pdf
build/galley impose examples/dawn.gal dawn-sheets.pdf --signature 12
build/galley build examples/dawn.gal cards.pdf --pages 11-12
```

[The workbook guide](docs/releases/v0.11.0.md) covers form fields, paper defaults and how to inspect the field schema.

## Review edits on a proof

```sh
build/galley build examples/dawn.gal corrections.pdf --proof
build/galley locate examples/dawn.gal 5 100 149.7
build/galley show map examples/dawn.gal > dawn.jsonl
```

[The proof guide](docs/releases/v0.12.0.md) covers layer controls, warning marks and mapping a point on screen to the manuscript line.

## Add a subject index

```sh
build/galley build examples/archive.gal archive.pdf
build/galley show subjects examples/archive.gal
build/galley impose examples/archive.gal archive-sheets.pdf --signature 16
```

[The Small Archive](examples/archive.gal) is a workshop on cataloguing a box of family papers. Its [subject index](docs/releases/v0.13.0.md) connects 36 topics and their aliases to the first match on each page.

## Fit a two-sided handbill

```sh
build/galley build examples/broadside.gal handbill.pdf
build/galley fit examples/broadside.gal 7
```

[An evening at the letterpress](examples/broadside.gal) uses balanced headlines and exact line counts. [The copyfitting guide](docs/releases/v0.14.0.md) explains how to preview alternatives and spot changes to later pages.

## Publish a field report

```sh
build/galley check examples/estuary.gal
build/galley build examples/estuary.gal estuary.pdf
```

Galley replaces an earlier PDF of the same name and leaves every other kind of file untouched. Run `mise run oracle` with qpdf and Poppler tools on PATH for independent syntax, text and rendering checks.

Use `# ` for a title, `## ` for a section heading and `> ` for a pull quote. Place `---` on its own line to start a new page. Blank lines separate paragraphs. Other line endings join with a single space.

The default report uses A4 pages and the PDF base fonts, which cover Western European text. Galley measures each word, minimizes squared line slack across the paragraph and penalizes short single-word endings. A word too long for the column is an error. It does not hyphenate automatically. Page breaks avoid leaving single lines from split paragraphs on either side of the break.

## Reports

```sh
build/galley build examples/census.gal census.pdf
```

See [the report guide](docs/releases/v0.2.0.md) for automatic contents, clickable bookmarks, tables, lists and bar charts.

## Local fonts

`build/galley font "$GALLEY_FONT"` inspects a local TrueType face. Use `build/galley subset "$GALLEY_FONT" examples/repertoire.txt selected.ttf` to produce a smaller face. See [the subset guide](docs/releases/v0.3.0.md) for accepted files and limits. No fonts are bundled.

## Unicode publication

```sh
build/galley build examples/archipelago.gal islands.pdf --font "$GALLEY_FONT"
GALLEY_FONT=/path/to/face.ttf mise run oracle
```

Supply a static TrueType face covering Latin, Greek and Cyrillic for this example. The optional proof also needs FreeType, Fontconfig, qpdf and Poppler. See [Unicode output and metadata](docs/releases/v0.4.0.md).

## Books and page plans

```sh
build/galley show plan examples/keeper.gal
build/galley build examples/keeper.gal crossing.pdf
build/galley show plan examples/keeper.gal --font "$GALLEY_FONT"
```

[The Last Crossing](examples/keeper.gal) is an A5 short story laid out for duplex printing. The [book guide](docs/releases/v0.5.0.md) explains page styles, chapter openings, blank backs, justified paragraphs and the coordinates in a page plan.

## Duplex printing and proof copies

```sh
build/galley impose examples/keeper.gal --signature 16 --plan
build/galley impose examples/keeper.gal sheets.pdf --signature 16
build/galley impose examples/keeper.gal inside.pdf --signature 16 --sheets 2
build/galley build examples/keeper.gal proof.pdf --pages 5-6,last
```

[The printing guide](docs/releases/v0.6.0.md) covers stock sizes, page ranges, binding order and optional marks. Use the same optional font path as the final argument on every command when printing an embedded edition.

## Cite another page

```sh
build/galley show references examples/pressroom.gal
build/galley build examples/pressroom.gal folded-proof.pdf
build/galley impose examples/pressroom.gal press-sheets.pdf --signature 8
```

[The folding guide](examples/pressroom.gal) explains its own sheet arrangement. The spread version includes crop marks and requires oversize stock. [Named destinations and cross-references](docs/releases/v0.7.0.md) describes the source syntax and final page checks.

## Annotate a story

```sh
build/galley build examples/lantern.gal lantern.pdf
```

[The Lantern Room](examples/lantern.gal) uses six footnotes and a pair of page references. The [notes guide](docs/releases/v0.8.0.md) covers authoring, layout limits, endnotes and custom headings.

## Control paragraph flow

```sh
build/galley build examples/auction.gal sale.pdf
```

[The Dome Sale](examples/auction.gal) sets a narrow auction catalogue with first-line and hanging indents. See [paragraph and page controls](docs/releases/v0.9.0.md) for precise break restrictions, local alignment and author-supplied hyphenation.

## Preflight a print run

```sh
build/galley check examples/pressroom.gal --strict
build/galley check examples/archipelago.gal --font "$GALLEY_FONT" --json
```

[Preflight and editorial checks](docs/releases/v0.10.0.md) covers the report, status codes, source locations and the scope of each check. Every PDF writer now verifies the layout before opening a file.
