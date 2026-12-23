# Books and booklets

How to set a text as a book, and how to turn that book into sheets of paper you can fold.

## A book

[The Last Crossing](../examples/keeper.gal) is a short story on A5 paper. Its header asks for the book style, a cover and a contents page.

```text
@paper a5
@style book
@cover The Last Crossing
@contents
```

```sh
galley build examples/keeper.gal crossing.pdf
```

The PDF has eight pages. In the book style

- the inner margin is wider than the outer one, to leave room for the fold,
- paragraphs are justified,
- every `@chapter` opens on a right-hand page, with a blank page before it where needed,
- left pages carry the title of the book at the top and right pages the title of the chapter.

Blank pages count in the page numbers. View the PDF as facing pages with a separate cover to see it as a reader will.

A justified line may shrink its spaces by a fifth or widen them by up to four fifths. A line that would need more stays ragged, and `galley check` tells you which one.

`galley show plan` lists every page with its side, its role and where its headings are, in points from the top left.

```sh
galley show plan examples/keeper.gal
```

## A booklet

```sh
galley impose examples/keeper.gal sheets.pdf
```

`impose` places two pages side by side on each side of a sheet. Print `sheets.pdf` at actual size on both sides, flipping on the short edge, with the printer's own booklet mode switched off. Put the second sheet inside the first, fold the stack down the middle, and the pages are in order. Two A5 pages fill a sheet of A4.

To see the order before you print, ask for the plan.

```sh
$ galley impose examples/keeper.gal --plan
pages=8 sheets=2 signatures=1 padding=0 stock=840x595pt
1 signature=1 depth=0 front=8|1 back=2b|7
2 signature=1 depth=1 front=6|3 back=4b|5
```

`8|1` means page 8 on the left and page 1 on the right. `2b` is a page of the book that is blank. `pad` is an empty place after the last page. Depth 0 is the outside sheet.

### Signatures

A signature is a stack of sheets folded together. Sixteen pages, or four sheets, is the most Galley puts in one unless you say otherwise. A longer book becomes several signatures of nearly equal size, to be bound one after the other.

```sh
galley impose examples/archive.gal --signature 8
```

The number is a multiple of 4 from 4 to 64.

### Trim marks and creep

`@marks crop` in the header adds a border of 18 points with corner marks and dashed fold ticks. The sheet is then larger than two pages, so it needs larger paper. There is no bleed.

In a thick booklet the inner sheets stick out at the edge. `@creep 100` moves the pages of each inner sheet towards the fold by 100 micrometres for every level of nesting. Fold a test copy, measure what sticks out and use that. The value goes from 1 to 500.

Neither setting changes what `galley build` writes.

## Some of the pages

```sh
galley build examples/keeper.gal proof.pdf --pages 5-6,last
galley impose examples/keeper.gal inside.pdf --sheets 2
```

`--pages` keeps the page numbers of the whole book. `--sheets` reprints both sides of one sheet, for the one the printer ate. Both take lists such as `1,3-5,8-`, `odd`, `even` and `last`. These editions are for paper: they have no links, and form fields show their default values.
