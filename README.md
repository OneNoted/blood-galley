# Galley

Typeset a manuscript and produce paginated, searchable PDF documents using Blood.

[Manuscript syntax and command reference](docs/reference.md)

## Build

Install [mise](https://mise.jdx.dev/). It builds the pinned [Transfusion](https://github.com/AfkaraLP/transfusion) interpreter once and shares it between projects.

```sh
mise install
mise run test
mise run run -- --help
```

## Try a complete publication

[The Dawn Count](examples/dawn.gal) is a twelve-page A5 workbook. It combines a linked guide, worked tables, a chart, footnotes and two reusable observation cards. The first PDF has 14 fillable fields. The second pairs the pages for duplex printing on three A4 sheets. The final command produces two loose cards.

```sh
mise run run -- preflight examples/dawn.gal --strict
mise run run -- build examples/dawn.gal dawn.pdf
mise run run -- impose examples/dawn.gal 12 dawn-sheets.pdf
mise run run -- extract examples/dawn.gal 11-12 cards.pdf
```

[The workbook guide](docs/releases/v0.11.0.md) covers form fields, paper defaults and how to inspect the field schema.

## Review edits on a proof

```sh
mise run run -- proof examples/dawn.gal corrections.pdf
mise run run -- locate examples/dawn.gal 5 100 149.7
mise run run -- map examples/dawn.gal > dawn.jsonl
```

[The proof guide](docs/releases/v0.12.0.md) covers layer controls, warning marks and mapping a point on screen to the manuscript line.

## Add a subject index

```sh
mise run run -- build examples/archive.gal archive.pdf
mise run run -- subjects examples/archive.gal
mise run run -- impose examples/archive.gal 16 archive-sheets.pdf
```

[The Small Archive](examples/archive.gal) is a workshop on cataloguing a box of family papers. Its [subject index](docs/releases/v0.13.0.md) connects 36 topics and their aliases to the first match on each page.

## Fit a two-sided handbill

```sh
mise run run -- build examples/broadside.gal handbill.pdf
mise run run -- fit examples/broadside.gal 7
```

[An evening at the letterpress](examples/broadside.gal) uses balanced headlines and exact line counts. [The copyfitting guide](docs/releases/v0.14.0.md) explains how to preview alternatives and spot changes to later pages.

## Publish a field report

```sh
mise run run -- check examples/estuary.gal
mise run run -- build examples/estuary.gal estuary.pdf
```

Choose a fresh output name. Galley leaves existing files untouched. Run `mise run proof` with qpdf and Poppler tools on PATH for independent syntax, text and rendering checks.

Use `# ` for a title, `## ` for a section heading and `> ` for a pull quote. Place `---` on its own line to start a new page. Blank lines separate paragraphs. Other line endings join with a single space.

The default report uses printable ASCII, A4 pages and PDF base fonts. Galley measures each word, minimizes squared line slack across the paragraph and penalizes short single-word endings. A word too long for the column is an error. It does not hyphenate automatically. Page breaks avoid leaving single lines from split paragraphs on either side of the break.

## Reports

```sh
mise run run -- build examples/census.gal census.pdf
```

See [the report guide](docs/releases/v0.2.0.md) for automatic contents, clickable bookmarks, tables, lists and bar charts.

## Local fonts

`mise run run -- font "$GALLEY_FONT"` inspects a local TrueType face. Use `mise run run -- subset "$GALLEY_FONT" examples/repertoire.txt selected.ttf` to produce a smaller face. See [the subset guide](docs/releases/v0.3.0.md) for accepted files and limits. No fonts are bundled.

## Unicode publication

```sh
mise run run -- embed "$GALLEY_FONT" examples/archipelago.gal islands.pdf
mise run fontproof
```

Supply a static TrueType face covering Latin, Greek and Cyrillic for this example. The optional proof also needs FreeType, Fontconfig, qpdf and Poppler. See [Unicode output and metadata](docs/releases/v0.4.0.md).

## Books and page plans

```sh
mise run run -- plan examples/keeper.gal
mise run run -- build examples/keeper.gal crossing.pdf
mise run run -- plan examples/keeper.gal "$GALLEY_FONT"
```

[The Last Crossing](examples/keeper.gal) is an A5 short story laid out for duplex printing. The [book guide](docs/releases/v0.5.0.md) explains page styles, chapter openings, blank backs, justified paragraphs and the coordinates in a page plan.

## Duplex printing and proof copies

```sh
mise run run -- fold examples/keeper.gal 16
mise run run -- impose examples/keeper.gal 16 sheets.pdf
mise run run -- reprint examples/keeper.gal 16 2 inside.pdf
mise run run -- extract examples/keeper.gal 5-6,last proof.pdf
```

[The printing guide](docs/releases/v0.6.0.md) covers stock sizes, page ranges, binding order and optional marks. Use the same optional font path as the final argument on every command when printing an embedded edition.

## Cite another page

```sh
mise run run -- refs examples/pressroom.gal
mise run run -- build examples/pressroom.gal folded-proof.pdf
mise run run -- impose examples/pressroom.gal 8 press-sheets.pdf
```

[The folding guide](examples/pressroom.gal) explains its own sheet arrangement. The spread version includes crop marks and requires oversize stock. [Named destinations and cross-references](docs/releases/v0.7.0.md) describes the source syntax and final page checks.

## Annotate a story

```sh
mise run run -- build examples/lantern.gal lantern.pdf
```

[The Lantern Room](examples/lantern.gal) uses six footnotes and a pair of page references. The [notes guide](docs/releases/v0.8.0.md) covers authoring, layout limits, endnotes and custom headings.

## Control paragraph flow

```sh
mise run run -- build examples/auction.gal sale.pdf
```

[The Dome Sale](examples/auction.gal) sets a narrow auction catalogue with first-line and hanging indents. See [paragraph and page controls](docs/releases/v0.9.0.md) for precise break restrictions, local alignment and author-supplied hyphenation.

## Preflight a print run

```sh
mise run run -- preflight examples/pressroom.gal --strict
mise run run -- preflight examples/archipelago.gal "$GALLEY_FONT" --json
```

[Preflight and editorial checks](docs/releases/v0.10.0.md) covers the report, status codes, source locations and the scope of each check. Every PDF writer now verifies the layout before opening a file.
