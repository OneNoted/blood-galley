# Fitting text

Controls for a single paragraph or heading, and for where lines and pages may break.

## One paragraph at a time

Put controls on the lines directly before a block. They end with that block.

```gal
@align center
Doors open at seven.

@inset 18 24
@indent 12
This paragraph is narrower than the others by 18 points on the left and 24 on the right. Its first line starts another 12 points in.

@hang 12
A. The first line starts at the edge and all the others are set in, also when the paragraph goes on over the page.
```

`@align` takes `left`, `right`, `center` or `justify`. All measures are whole points, 72 to the inch, and at least 36 must be left for the text.

## Keeping things together

`@keep` holds a paragraph, a quote, a list item or a table on one page. A kept table moves whole to the next page, and fails if it is taller than a page. `@keep next` also holds the start of whatever follows, which is how a caption stays with its chart.

```gal
@keep next
@align center
Opening bids in pounds
@bar 90 Telescope
@bar 45 Clock drive
@bar 20 Chair
```

These go in the header and apply to the whole text:

- `@split 3 2` leaves at least three lines of a paragraph before a page break and two after it. The default is two and two.
- `@tie Lot` never ends a line between the word Lot and the next word.
- `@hyphen obser-va-tory` lets observatory break at the hyphens. Galley knows no language, so it hyphenates only the words you list. A table, a heading or a note never hyphenates.

A line also breaks after a hyphen typed in the text, after `/`, `.`, `?` and similar signs in a web address, and at a zero width space (U+200B). These breaks add no hyphen, and the zero width space prints nothing.

[The Dome Sale](../examples/auction.gal) is a one-page auction catalogue that uses all of this.

## Headlines and handbills

`@balance` spreads a heading or paragraph evenly over as few lines as possible, the last line included. `@lines 2` asks for an exact number of lines.

```gal
@balance
@lines 2
@align center
# An evening at the letterpress
```

The type size never changes. If the text can't be set in that many lines, Galley says so at the line and writes nothing.

`galley fit` tries the alternatives for you. Give it the manuscript and a line inside the block.

```sh
galley fit examples/broadside.gal 7
```

The answer is JSON. `automatic` is the layout without `@lines`. `choices` has up to two lines fewer and two more, each with the position of every word and the headings that would move to another page as a result. The whole document is set again for every choice, so page references and warnings in it are right.

[An evening at the letterpress](../examples/broadside.gal) is a two-sided handbill to try this on.
