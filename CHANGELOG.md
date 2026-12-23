# Changelog

## 0.15.0

Galley now builds with [Blood](https://blood-lang.org) itself, and runs in a web page as well as on the command line.

### New

- A [page in the browser](https://onenoted.github.io/blood-galley/) sets a manuscript while you type, marks mistakes at their line and saves the PDF.
- `build/galley.wasm` and `wasm/galley.js` do the same for other pages. The library is also a Blood package of its own.
- The built-in fonts cover Western European text: accents, curly quotes, dashes and the euro sign.
- PDFs are compressed. The Dawn Count went from 34 to 23 KB.
- `build` and `impose` choose a name for the PDF if you don't give one, and `-` writes to standard output.
- Every command has `--help`, and a mistyped one gets a suggestion.
- Lists have round bullets, prices and headings of number columns align right, and listed words also hyphenate inside quotes and brackets.
- Columns of numbers and right-aligned text end on exactly the same edge.
- A no-break space keeps two words together.

### Changed

- `embed` is now `build --font`, `proof` is `build --proof` and `extract` is `build --pages`.
- `reprint` is now `impose --sheets` and `fold` is `impose --plan`. The signature size is `--signature`.
- `preflight` is now `check`. `plan`, `refs`, `subjects`, `fields` and `map` are `show plan`, `show references` and so on.
- The font is always `--font FACE.ttf`, no longer the last argument.
- `build` replaces an earlier PDF and keeps its permissions. It still refuses to overwrite any other kind of file.
- The exit status is 1 for a problem and 2 for a malformed command. It was 2, 3 or 4.
- An unknown `@command` in a manuscript is an error. It used to be printed as text.
- `@contents` has to come before the first block.
- In JSON, `source` is now `line`, a missing value is `null` instead of 0, `unit` is gone, and `locate` puts its answer under `hit`.

### Gone

- `specimen`. The files in `examples/` show more.

## Earlier versions

- 0.14.0: balanced headlines, exact line counts and `fit`
- 0.13.0: subject index
- 0.12.0: proof with layers, `locate` and `map`
- 0.11.0: form fields and lines for handwriting
- 0.10.0: typographic warnings and a report for scripts
- 0.9.0: alignment, indents, keeping blocks together and listed hyphenation
- 0.8.0: footnotes and endnotes
- 0.7.0: page references and named destinations
- 0.6.0: booklet sheets, page ranges, trim marks and creep
- 0.5.0: book style, chapters, covers, A5 and Letter paper
- 0.4.0: embedded TrueType fonts and document metadata
- 0.3.0: font subsetting
- 0.2.0: contents, bookmarks, tables, lists and bar charts
- 0.1.0: paragraphs, headings and quotes on numbered pages
