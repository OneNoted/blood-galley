# Forms

A form in Galley is part of the text. In the PDF it can be filled in, and on paper it is a line to write on.

```gal
@value route Reed Walk
@value complete no

@field route Route name
@field date Date and observer
@check complete All stations visited
@rule 3
```

`@field` is a single line of text and `@check` a box to tick. The first word is the name of the field in the PDF, which has to be unique. The rest is the label. `@rule 3` draws three lines for handwriting and is not a field.

`@value` goes in the header and gives a field its default: text in the characters of Western Europe, or any character the [font](fonts.md) has when `--font` is used, or `yes` or `no` for a box. A default that is too long for its line is an error.

[The Dawn Count](../examples/dawn.gal) is a workbook with fourteen fields on two cards.

```sh
galley build examples/dawn.gal dawn.pdf
galley build examples/dawn.gal cards.pdf --pages 11-12
galley show fields examples/dawn.gal
```

The first PDF has working fields for any reader that supports AcroForm. The second has the two cards ready to print, with the defaults drawn in and no fields. `show fields` lists names, labels, defaults and positions as JSON, measured from the lower left as in the PDF itself.

What readers type stays in their copy of the PDF. Galley doesn't read filled-in forms, fields don't calculate, and the document contains no scripts. Default answers are drawn in the document's font when it has one. What readers type appears in the built-in Times even then, so letters outside Western Europe depend on the PDF reader.
