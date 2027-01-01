# Notes, page references and an index

Anything that points from one page to another is worked out by Galley and becomes a link in the PDF.

## Page references

Give a heading a name with `@label` on the line before it. Write the name in double brackets to get its page number.

```gal
@contents
Read the table on page [[pairs]].

@label pairs
## A key to the sheets

| Sheet | Left | Right |
| Outside | 8 | 1 |
```

The reference may come before the heading. If a page number gets wider and pushes a heading to the next page, Galley sets the text again until all numbers are right. After sixteen attempts without agreement it stops with an error, and a page break or a small edit will settle it.

Names start with a letter and have up to 64 letters, digits, hyphens or underscores. An unknown or doubled name is an error at its line. Every label is also a named destination that other documents can link to.

`galley show references` lists the labels, their pages and the lines that cite them.

```sh
galley show references examples/pressroom.gal
```

## Footnotes and endnotes

```gal
@notes foot

The first entry is dated October.[^date]

@note date The year is missing from this page.
```

With `@notes foot` a note stands at the foot of the page that calls it, and the text above makes room. A note is never split. If a note doesn't fit, the lines that call it move to the next page with it.

Without that line, or with `@notes end Marginalia`, the notes are collected on their own page at the end. The words after `end` are its title.

Notes are numbered in the order of their calls, so moving a paragraph renumbers them. Each note has exactly one call. The number links to the note, and the number at the note links back. [The Lantern Room](../examples/lantern.gal) uses six of them to tell half of its story.

## Web addresses

A word that starts with `https://` or `http://` becomes a link to that address in the reading edition, without the punctuation that follows it. An address may continue over two lines, and both parts are links. The pages and imposed sheets keep the address as text without a link.

## Contents

`@contents` in the header lists every chapter and section with its page. A title after it replaces the word Contents. The same headings become the bookmarks of the PDF, with or without a contents page.

## Index

```gal
@index find Subject index
@term Correspondence | letters | letter
@term Dock Street | Ferry Lane
@term Map | maps

## The blue box

Two letters mention Ferry Lane. A map gives the name Dock Street.
See page [[find]] for other references.
```

`@index` takes a label and a title. Each `@term` is a subject, followed by other ways to write it. Galley looks for them in paragraphs, quotes, lists and headings, but not in tables, forms or notes. Upper and lower case count as the same for the letters A to Z, and a phrase may run over the end of a line. A dash, an ellipsis or a slash ends a word, so harbour is also found in harbour—the and harbour/market. In the index each page number links to the first mention on that page.

`galley show subjects` prints every subject with its pages as JSON, also without `@index`. A term that the text never mentions is a warning in `galley check`.

[The Small Archive](../examples/archive.gal) has 36 terms on fifteen pages.
