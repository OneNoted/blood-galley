# Galley reference

Everything a manuscript can contain, and every command. The guides explain one topic each:

- [Books and booklets](books-and-booklets.md)
- [Notes, page references and an index](notes-and-references.md)
- [Fitting text](fitting-text.md)
- [Forms](forms.md)
- [Proofs and checks](proofs-and-checks.md)
- [Fonts](fonts.md)
- [Use Galley from a program](library.md)

## Manuscript

Save a UTF-8 text file. Galley leaves out soft hyphens, composes decomposed accents, normalizes whitespace and joins adjacent prose lines into one paragraph. A zero width space (U+200B) marks a place where a line may break and is not printed. Leave a blank line between paragraphs. Put each directive, heading, list item and table row on its own line. The default fonts cover Western European text, including accents, curly quotes, dashes and the euro sign. Other characters in the visible text require a [TrueType font of your own](fonts.md). Use left-to-right text that does not require complex shaping or kerning. Quotes are printed as you type them, straight or curly.

```gal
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

Save this as `walk.gal` and run `galley build walk.gal`. It writes `walk.pdf`, and a second run replaces it.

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
| `@index ID TITLE` | Append a named [subject index](notes-and-references.md#index). The optional title defaults to Index. |
| `@term NAME` | Repeatable. Match a subject and optional aliases separated by vertical bars. Works with or without a printed index. |
| `@split 2 2` | Set minimum lines before and after a paragraph split. Each count accepts 1 through 8. |
| `@hyphen house-boat` | Repeatable. Declare discretionary breaks for a case-sensitive prose word. |
| `@tie Fig.` | Repeatable. Keep this exact word with the next word. |
| `@value ID TEXT` | Repeatable for different form fields. Supply a Western European answer, or characters the embedded font has with `--font`, or `yes` or `no` for a checkbox. |
| `@marks crop`, `@creep 100` | Add trim and fold marks to imposed sheets or shift inner panels by micrometres per nested sheet. Creep accepts 1 through 500. |

## Blocks

| Prefix | Result |
| --- | --- |
| `# Title` | Display title in the page body. |
| `@chapter Title` | New chapter on a fresh page. |
| `## Heading` | Section heading. |
| `> Text` | Pull quote. |
| `- Item` or `+ Item` | Bulleted or sequentially numbered list item. Numbered lists restart after any other block; `@number 3` before an item sets its number. |
| `---` | Start the next content on a fresh page. Consecutive breaks coalesce. |

## Escapes

Put a backslash before `#`, `>`, `-`, `+`, `@`, `|` or `[` to print that sign as text. For example, `\|` puts a vertical bar in a table cell and `\[[name]]` prints double brackets without making a page reference. A backslash before any other character is printed as it is.

## Local controls

Put one or more controls immediately before their target block, ahead of any `@label`. Each control applies once. Dimensions are integer points, 72 per inch.

| Control | Target and effect |
| --- | --- |
| `@align center` | Left, center or right for headings and paragraphs. Use `@align justify` on unbalanced paragraphs. |
| `@inset 20 24` | Inset both sides of a paragraph. |
| `@indent 12` or `@hang 12` | Inset the first line or continuation lines. Leave at least 36 points of text measure after all insets. |
| `@keep` | Hold a paragraph, pull quote, list item or table on one page. |
| `@keep next` | Also hold the start of the following prose, worksheet, chart or table. |
| `@balance` | Distribute text across the fewest lines, including the last line. Applies to headings and prose. |
| `@lines 3` | Require an exact count for a heading or prose block. Accepts 1 through 64. Use [fit](fitting-text.md#headlines-and-handbills) to compare alternatives. |
| `@number 3` | Set the number of the next numbered item. Later items continue from it. |

## Links and notes

Use identifiers beginning with an ASCII letter followed by letters, digits, hyphens or underscores. The limit is 64 characters. Identifiers are case sensitive.

* Put `@label ID` directly before a section or chapter. Cite it from prose as `[[ID]]`. Galley inserts the physical page number, including front matter and blanks.
* Place a call such as `[^dock]` in prose. Define it once on a separate line with `@note dock TEXT`. Each note has one call. The number and note marker link to each other.
* Keep calls and page references in separate words. Punctuation can touch the brackets. Both work in paragraphs, quotes and list items.

## Tables and charts

```gal
| Station | Count |
| Bridge | 12 |
| Quay | 7 |

@keep next
Visits per station
@bar 12 Bridge
@bar 7 Quay
```

Tables require two to eight columns, nonempty headings and at least one body row. A blank line ends a table. Galley repeats the header when a table continues on another page. Each chart stays on one page. Values are integers from 0 to 999999. Consecutive bars share a scale that starts at zero, and the longest is marked. A label takes at most 180 points. Columns of numbers align right, and the longest word sets the least width of a column. Short columns get enough width to keep their cells on one line before the rest is divided among longer columns. Insert a caption or another block to separate charts, since blank lines alone do not start a new one.

## Forms

Use `@field ID Label` for a single-line text answer, `@check ID Label` for a checkbox and `@rule 3` for three handwriting lines. Field identifiers must be unique. Reading and proof editions have active controls. Extraction and imposition draw the manuscript defaults. They read the manuscript directly, so edits saved in a PDF viewer do not transfer to print editions.

## Commands

The commands assume that `galley` is on your PATH, see [Install](../README.md#install). Each one takes `--help`. Brackets indicate an optional argument. Pass the same `--font FACE.ttf` on every command for an embedded publication.

| Command | Output |
| --- | --- |
| `build MANUSCRIPT [PDF] [--font FACE.ttf]` | Reading edition with links, bookmarks and form fields. The PDF goes beside the manuscript unless you name it. `-` writes to standard output. |
| `build MANUSCRIPT [PDF] --proof` | [Layered proof](proofs-and-checks.md#proof) with source numbers and annotation highlights. |
| `build MANUSCRIPT [PDF] --pages PAGES` | Selected pages in original order with their original folios, ready to print. |
| `impose MANUSCRIPT [PDF] [--signature N]` | Paired duplex panels ready for folding. |
| `impose MANUSCRIPT [PDF] --sheets SHEETS` | Both sides of the selected physical sheets. |
| `impose MANUSCRIPT --plan` | Left and right panels on each side of each sheet, without writing a file. |
| `check MANUSCRIPT [--strict] [--json]` | Errors and typographic warnings with their manuscript lines. |
| `show plan MANUSCRIPT` | Page roles, trim, bounds and headings. |
| `show references MANUSCRIPT` | Named destinations and page citations. |
| `show subjects MANUSCRIPT` | Subject counts and physical page locations as JSON. |
| `show fields MANUSCRIPT` | Field names, defaults and PDF rectangles as JSON. |
| `show map MANUSCRIPT` | One JSON record per page, measured in thousandths of a point from the upper left. |
| `locate MANUSCRIPT PAGE X Y` | The source word, control or link at a point, in points from the upper left. |
| `fit MANUSCRIPT LINE` | Automatic and exact line counts for one block, including later headings that move. |
| `font FACE.ttf` | Whether a font file can be embedded. |
| `subset FACE.ttf TEXTFILE OUTPUT.ttf` | A subset covering the characters in a text file. |

Status 0 means success. Status 1 means a problem in the manuscript, a font or a file, and with `--strict` also a warning. Status 2 means a malformed command. When writing a PDF, Galley can replace an earlier PDF of the same name. Otherwise it writes only to a new or empty file.

## Printing

The signature size is the maximum pages per signature, a multiple of four from 4 to 64, and defaults to 16. Selections count from one and accept `all`, `odd`, `even`, `last`, single numbers and ranges such as `1,3-5,8-`. Overlapping selections print once. Print the imposed PDF at actual size, duplex on the short edge. Use oversize stock for crop marks. See [booklets](books-and-booklets.md#a-booklet) for the order of the pages and nesting.
