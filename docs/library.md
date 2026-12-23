# Use Galley from a program

## In a browser

`mise run build` writes `build/galley.wasm`. [`wasm/galley.js`](../wasm/galley.js) is the module that loads it. It has no dependencies.

```js
import { load, editions } from './galley.js'

const galley = await load(fetch('galley.wasm'))
const { pdf, report } = galley.build('# Hello\n\nSet in the browser.')
```

| Call | Answer |
| --- | --- |
| `build(text, { font, edition })` | `{ pdf }` with the bytes, or `{ report }` if there is a mistake |
| `check(text, { font })` | the report |
| `map(text, { font })` | `{ pages }` with the place and line of every word, or `{ report }` |

`font` is the content of a TrueType file as a `Uint8Array`. `edition` is `editions.reading`, `editions.proof` or `editions.sheets`. A report is the object that `galley check --json` prints.

```json
{"pages":0,"blanks":0,"runs":0,"fields":0,"notes":0,"links":0,"errors":1,"warnings":0,"issues":[{"severity":"error","code":"manuscript","page":null,"line":2,"message":"unknown page label lost"}]}
```

The calls are synchronous and take a few milliseconds for a dozen pages. For whole books, call them in a worker. The web server has to send the file as `application/wasm`.

[`site/app.js`](../site/app.js) is a complete editor on these three calls, and [`site/paper.js`](../site/paper.js) draws the PDFs that Galley writes as SVG.

## In Blood

```sh
blood pkg add https://github.com/OneNoted/blood-galley --branch main --path galley --name galley
```

```blood
namespace letter

pub fn main() needs { std.sys.Fs } fails { galley.Error, std.sys.IoError } {
    let book = galley.Manuscript.parse("# Hello\n\nSet from Blood.")?.typeset(.Standard)?
    std.sys.Fs.write_atomic("hello.pdf", book.to_pdf())?
}
```

A `Manuscript` is the parsed text and a `Book` the finished layout. A book can be written as a PDF (`to_pdf`), a proof (`to_proof`), chosen pages (`extract`) or sheets (`gather`, then `impose`), and asked for its warnings (`review`). No function in the package needs files, network or clock, and `galley.Error` carries the line of a mistake.
