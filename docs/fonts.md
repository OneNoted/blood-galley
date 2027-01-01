# Fonts

## The built-in ones

Without a font of your own Galley uses Times for text and Helvetica Bold for headings. Every PDF reader has them or a stand-in of the same width, so they are not in the file, and the file stays small. They cover the languages of Western Europe with accents, curly quotes, dashes and the euro sign. Any other character is an error at its line.

## Your own

```sh
galley build examples/archipelago.gal islands.pdf --font MyFont.ttf
```

[That example](../examples/archipelago.gal) mixes Swedish, Greek and Russian. The PDF carries only the characters it uses. Text can still be searched and copied.

Give the same `--font` to every command for a document, since other widths make other line breaks and other page numbers. One font sets everything, headings too, so there is no bold.

The font has to be

- a TrueType file (`.ttf`) with outlines of its own, not a collection, a variable font or OpenType with CFF outlines,
- allowed to be embedded and cut down, according to the flags inside it. Galley refuses it otherwise. Whether its terms allow what you do with it is for you to check.

`galley font` tells you if a file will do. It also checks that the font has digits for page numbers and that they are not too wide.

```sh
$ galley font LiberationSerif-Regular.ttf
LiberationSerif-Regular.ttf: 2602 glyphs, 2048 units per em, can be embedded
```

Galley places one character after the other from left to right. It has no kerning and no ligatures, and it can't set scripts that join or reorder letters, such as Arabic or Devanagari.

## A smaller font file

`galley subset` writes a font with only the characters of a text file.

```sh
$ galley subset LiberationSerif-Regular.ttf examples/repertoire.txt small.ttf
small.ttf: 27 characters, 37 glyphs, 15100 bytes
```

There are more glyphs than characters because an accented letter can be made of several. The new font keeps its name, so don't install it next to the original. Kerning and other layout tables are left out.

It never replaces a font that is already there, so give each one a new name.
