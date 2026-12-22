# Galley reference

[Manuscript](#manuscript) · [Blocks](#blocks) · [Local controls](#local-controls) · [Links and notes](#links-and-notes) · [Tables and charts](#tables-and-charts) · [Forms](#forms) · [Commands](#commands) · [Printing](#printing)

## Manuscript

Save a UTF-8 text file. Galley normalizes whitespace and joins adjacent prose lines into one paragraph. Leave a blank line between paragraphs. Put each directive, heading, list item and table row on its own line. The default fonts support printable ASCII. Other characters in the visible text require an [embedded static TrueType face](releases/v0.4.0.md) with the necessary glyphs. Use left-to-right text that does not require complex shaping or kerning.

```text
@paper a5
@style book
@cover A walk to the quay
@notes foot
@language en
@contents

@label quay
@chapter The old bridge

From the quay, look for a pair of white posts.[^posts]
Turn to page [[path]] to find the return route.

---
@label path
## The towpath

Follow the river back to the bridge on page [[quay]].

@note posts These once marked the ferry landing.
```

Save this as `walk.gal` and run `mise run run -- build walk.gal walk.pdf`. Choose a fresh output name each time.

### Header

Place settings before the first block. Each setting occurs at most once unless marked repeatable. Omit optional settings to use the defaults.

| Setting | Meaning |
| --- | --- |
| `@paper a4` | Choose `a4`, `a5` or `letter`. |
| `@style report` | Choose `report` or `book`. A book mirrors margins, justifies paragraphs and opens chapters on a right-hand page. |
| `@cover TITLE` | Set the document title and add a separate cover. Otherwise the first `#` title supplies the PDF title. |
| `@author TEXT`, `@subject TEXT`, `@language en-GB` | Supply document metadata. The cover includes the author when present. |
| `@contents TITLE` | Add linked chapter and section entries. The optional title defaults to Contents. |
| `@notes foot` | Place notes on the calling page. The default is `@notes end`, which accepts an optional title. |
| `@index ID TITLE` | Append a named [subject index](releases/v0.13.0.md). The optional title defaults to Index. |
| `@term NAME` | Repeatable. Match a subject and optional aliases separated by vertical bars. Works with or without a printed index. |
| `@split 2 2` | Set minimum lines before and after a paragraph split. Each count accepts 1 through 8. |
| `@hyphen house-boat` | Repeatable. Declare discretionary breaks for a case-sensitive prose word. |
| `@tie Fig.` | Repeatable. Keep this exact word with the next word. |
| `@value ID TEXT` | Repeatable for different form fields. Supply a printable ASCII answer or `yes` or `no` for a checkbox. |
| `@marks crop`, `@creep 100` | Add trim and fold marks to imposed sheets or shift inner panels by micrometres per nested sheet. Creep accepts 1 through 500. |

## Blocks

| Prefix | Result |
| --- | --- |
| `# Title` | Display title in the page body. |
| `@chapter Title` | New chapter on a fresh page. |
| `## Heading` | Section heading. |
| `> Text` | Pull quote. |
| `- Item` or `+ Item` | Bulleted or sequentially numbered list item. |
| `---` | Start the next content on a fresh page. Consecutive breaks coalesce. |

## Local controls

Put one or more controls immediately before their target block, ahead of any `@label`. Each control applies once. Dimensions are integer points, 72 per inch.

| Control | Target and effect |
| --- | --- |
| `@align center` | Left, center or right for headings and paragraphs. Use `@align justify` on unbalanced paragraphs. |
| `@inset 20 24` | Inset both sides of a paragraph. |
| `@indent 12` or `@hang 12` | Inset the first line or continuation lines. Leave at least 36 points of text measure after all insets. |
| `@keep` | Hold a paragraph, pull quote or list item on one page. |
| `@keep next` | Also hold the start of the following prose, worksheet, chart or table. |
| `@balance` | Distribute text across the fewest lines, including the last line. Applies to headings and prose. |
| `@lines 3` | Require an exact count for a heading or prose block. Accepts 1 through 64. Use [fit](releases/v0.14.0.md) to compare alternatives. |

## Links and notes

Use identifiers beginning with an ASCII letter followed by letters, digits, hyphens or underscores. The limit is 64 characters. Identifiers are case sensitive.

* Put `@label ID` directly before a section or chapter. Cite it from prose as `[[ID]]`. Galley inserts the physical page number, including front matter and blanks.
* Place a call such as `[^dock]` in prose. Define it once on a separate line with `@note dock TEXT`. Each note has one call. The number and note marker link to each other.
* Keep calls and page references in separate words. Punctuation can touch the brackets. Both work in paragraphs, quotes and list items.

## Tables and charts

```text
| Station | Count |
| Bridge | 12 |
| Quay | 7 |

@keep next
Visits per station
@bar 12 Bridge
@bar 7 Quay
```

Tables require two to eight columns, nonempty headings and at least one body row. Galley repeats the header when a table continues on another page. Each chart stays on one page. Values are integers from 0 to 999999. Consecutive bars share a scale. Insert a caption or another block to separate charts, since blank lines alone do not start a new one.

## Forms

Use `@field ID Label` for a single-line text answer, `@check ID Label` for a checkbox and `@rule 3` for three handwriting lines. Field identifiers must be unique. Reading and proof editions have active controls. Extraction and imposition draw the manuscript defaults. They read the manuscript directly, so edits saved in a PDF viewer do not transfer to print editions.

## Commands

Prefix each invocation with `mise run run --`. Brackets indicate an optional argument. Use the same font path throughout an embedded publication.

| Command | Output |
| --- | --- |
| `build INPUT PDF` | Reading edition in base fonts. |
| `embed FONT INPUT PDF` | Reading edition with a subset of a local TrueType font. |
| `check INPUT` | Check base-font layout and report page count. |
| `preflight INPUT [FONT] [--strict] [--json]` | Editorial and structural report. Strict mode returns status 4 for warnings. |
| `plan INPUT [FONT]` | Page roles, trim, bounds and headings. |
| `refs INPUT [FONT]` | Named destinations and page citations. |
| `subjects INPUT [FONT]` | Subject counts and physical page locations as JSON. |
| `fields INPUT [FONT]` | Field names, defaults and PDF rectangles as JSON. |
| `proof INPUT PDF [FONT]` | [Layered proof](releases/v0.12.0.md) with source numbers and annotation highlights. |
| `map INPUT [FONT]` | One JSON record per page, measured in thousandths of a point from the upper left. |
| `locate INPUT PAGE X Y [FONT]` | Identify a source word, control or link. Supply point coordinates from the upper left. |
| `fit INPUT LINE [FONT]` | Compare automatic and exact line counts, including later headings that move. |
| `font FONT` | Inspect an installed font file. |
| `subset FONT TEXTFILE OUTPUT.ttf` | Save a subset covering the characters in a text file. |
| `specimen PDF` | Write a minimal built-in example. |

Malformed commands and composition errors return status 2. File errors return status 3. An existing output file always causes a file error.

## Printing

| Command | Output |
| --- | --- |
| `extract INPUT PAGES PDF [FONT]` | Selected pages in original order with their original folios. |
| `fold INPUT SIZE [FONT]` | Sheet plan showing left and right panels on each side. |
| `impose INPUT SIZE PDF [FONT]` | Paired duplex panels ready for folding. |
| `reprint INPUT SIZE SHEETS PDF [FONT]` | Both sides of the selected physical sheets. |

SIZE is the maximum pages per signature, a multiple of four from 4 to 64. Selections count from one and accept `all`, `odd`, `even`, `last`, single numbers and ranges such as `1,3-5,8-`. Overlapping selections print once. Print the imposed PDF at actual size, duplex on the short edge. Use oversize stock for crop marks. See [booklet printing](releases/v0.6.0.md) for panel order and nesting.
