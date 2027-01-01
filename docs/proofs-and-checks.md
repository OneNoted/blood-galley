# Proofs and checks

Finding what is wrong before it is printed.

## Check

```sh
$ galley check examples/keeper.gal
examples/keeper.gal: 8 pages, 6 links, no warnings
```

A mistake in the manuscript stops every command. It names the line, and no file is written.

```sh
$ galley build walk.gal
walk.gal:6: unknown page label paht
```

A warning is a place to look at. The PDF is written anyway.

| Warning | JSON code |
| --- | --- |
| the line stays ragged to avoid wide spaces | `loose` |
| one short word ends the paragraph | `short-end` |
| three lines in a row end in hyphens | `ladder` |
| the page ends with a heading | `stranded` |
| only the end of a paragraph is on this page | `short-page` |
| the running title is cut at a word | `running-head` |
| the text never mentions a term | `unused-term` |

`--strict` turns warnings into exit status 1, for scripts. `--json` prints one object with counts and a list of issues, each with severity, code, page, line and message. A page or line that doesn't apply is `null`. A manuscript or font that cannot be read is also one error, with code `file` and null line and page.

## Proof

```sh
galley build examples/dawn.gal --proof
```

This writes `examples/dawn-proof.pdf`: the same pages with marks in three layers that a PDF reader can switch on and off.

- **Frame and baselines**: the text area in blue, a dotted line under every line of type and a dashed one above the footnotes.
- **Manuscript lines and warnings**: the line number of the manuscript in the margin, with an exclamation mark where there is a warning.
- **Links and fields**: links outlined in magenta and form fields in green.

Not every reader has layers. Those that don't will show all the marks.

## From the page back to the text

```sh
$ galley locate examples/dawn.gal 5 100 149.7
{"page":5,"x":100000,"y":149700,"hit":{"kind":"run","role":"chapter","line":16,"word":"Choose"}}
```

The arguments are a page and a point on it, counted in points from the upper left. In a picture at 144 dpi, halve the pixels. The answer is a word, a link, a field, a box or bare paper.

`galley show map` prints every page as one line of JSON, with the position, width and manuscript line of each word in thousandths of a point. A link to another page has `target` and `top`, the destination page and its position; a web address link has `url` and neither `target` nor `top`. `galley locate` reports links the same way. The [page in the browser](https://onenoted.github.io/blood-galley/) uses it to jump from a word to its line.
