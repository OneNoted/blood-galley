const TOKEN = /\s*(?:(<<|>>|\[|\])|(\/[^\s<>[\]()/]*)|(\d+) 0 R(?!\w)|([-+]?[\d.]+)|<([0-9A-Fa-f]*)>|\(((?:\\.|[^\\()])*)\)|([A-Za-z*'"]+))/sy

const windows1252 = new TextDecoder('windows-1252')

function* read(source, from = 0) {
  const scan = new RegExp(TOKEN)
  scan.lastIndex = from
  const open = []
  for (let found = scan.exec(source); found; found = scan.exec(source)) {
    const [, mark, name, ref, number, hex, string, word] = found
    let value
    if (mark === '<<' || mark === '[') {
      open.push([])
      continue
    }
    if (mark === ']') value = open.pop()
    else if (mark === '>>') value = dictionary(open.pop())
    else if (name) value = name
    else if (ref) value = { ref: Number(ref) }
    else if (number) value = Number(number)
    else if (hex !== undefined) value = { hex }
    else if (string !== undefined) value = { text: string.replace(/\\(.)/gs, '$1') }
    else value = { word }
    if (open.length) open.at(-1).push(value)
    else yield value
  }
}

function dictionary(list) {
  const entries = {}
  for (let i = 0; i < list.length; i += 2) entries[list[i].slice(1)] = list[i + 1]
  return entries
}

async function inflate(bytes) {
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate'))
  return windows1252.decode(await new Response(stream).arrayBuffer())
}

const escape = (text) => text.replace(/[&<>"]/g, (char) => `&#${char.charCodeAt(0)};`)
const round = (number) => Math.round(number * 1000) / 1000
const ink = (...shares) => {
  const [red, green, blue] = shares.length === 1 ? [shares[0], shares[0], shares[0]] : shares
  return `rgb(${[red, green, blue].map((share) => Math.round(share * 255)).join(' ')})`
}

const families = { '/Times-Roman': 'serif', '/Helvetica-Bold': 'sans', '/Courier': 'mono' }

export function openPdf(bytes) {
  const source = windows1252.decode(bytes)
  const table = Number(source.slice(source.lastIndexOf('startxref') + 9).trim().split('\n')[0])
  const rows = source.slice(table, source.indexOf('trailer', table)).split('\n').slice(2)
  const offsets = rows.map((row) => Number(row.slice(0, 10)))

  const object = (ref) => read(source, source.indexOf('obj', offsets[ref.ref]) + 3).next().value
  const resolve = (value) => (value?.ref ? object(value) : value)
  const packed = (ref) => {
    const start = source.indexOf('stream\n', offsets[ref.ref]) + 7
    return bytes.subarray(start, start + object(ref).Length)
  }
  const content = (ref) => inflate(packed(ref))

  const fonts = new Map()
  async function font(ref) {
    if (!fonts.has(ref.ref)) fonts.set(ref.ref, describe(object(ref)))
    return fonts.get(ref.ref)
  }
  async function describe(entry) {
    if (entry.Subtype === '/Type1') return { family: families[entry.BaseFont], decode: (string) => string.text }
    const letters = new Map()
    for (const [, code, points] of (await content(entry.ToUnicode)).matchAll(/<(\w{4})> <(\w+)>/g)) {
      const units = points.match(/.{4}/g).map((unit) => parseInt(unit, 16))
      letters.set(code, String.fromCharCode(...units))
    }
    const decode = (string) => string.hex.match(/.{4}/g).map((code) => letters.get(code) ?? '').join('')
    return { family: 'embedded', decode }
  }
  const fontsOf = async (resources) => {
    const named = Object.entries(resolve(resources?.Font) ?? {})
    return Object.fromEntries(await Promise.all(named.map(async ([name, ref]) => [`/${name}`, await font(ref)])))
  }

  const trailer = read(source, source.indexOf('trailer', table) + 7).next().value
  const kids = object(object(trailer.Root).Pages).Kids
  const numbers = new Map(kids.map((kid, i) => [kid.ref, i + 1]))

  const pages = kids.map((kid, i) => {
    const page = object(kid)
    const [, , width, height] = page.MediaBox
    const notes = (page.Annots ?? []).map(resolve)

    async function paint({ links = true } = {}) {
      const out = draw(await content(page.Contents), height, await fontsOf(page.Resources))
      for (const note of notes) {
        const [left, bottom, right, top] = note.Rect
        const area = `x="${left}" y="${height - top}" width="${right - left}" height="${top - bottom}"`
        if (note.Subtype === '/Widget') {
          out.push(`<rect class="field" ${area}/>`)
          const shown = note.AS ? note.AP.N[note.AS.slice(1)] : note.AP.N
          const form = object(shown)
          out.push(...draw(await content(shown), height, await fontsOf(form.Resources), left, bottom))
          continue
        }
        if (note.BS) {
          const y = height - bottom - 0.5
          out.push(`<path d="M${left} ${y}H${right}" stroke="${ink(...note.C)}" stroke-width="${note.BS.W}"/>`)
        }
        if (!links) continue
        if (note.Dest) {
          const [target, , , y] = note.Dest
          const goal = numbers.get(target.ref)
          const title = escape(note.Contents.text ?? '')
          out.push(`<a href="#page-${goal}" data-page="${goal}" data-top="${resolve(target).MediaBox[3] - y}" aria-label="${title}">`)
        } else if (note.A?.S === '/URI' && note.A.URI) {
          const address = note.A.URI.text ?? ''
          const title = escape(note.Contents?.text ?? address)
          out.push(`<a href="${escape(address)}" target="_blank" rel="noopener" aria-label="${title}">`)
        } else continue
        out.push(`<rect class="link" ${area}/></a>`)
      }
      return out.join('')
    }
    const key = () => `${width} ${height} ${JSON.stringify(notes)} ${windows1252.decode(packed(page.Contents))}`
    return { number: i + 1, width, height, key, paint }
  })
  return { pages, title: object(trailer.Info).Title?.text ?? '' }
}

function draw(source, height, fonts, left = 0, bottom = 0) {
  const out = []
  const kept = []
  const groups = []
  let pen = { fill: 'rgb(0 0 0)', stroke: 'rgb(0 0 0)', width: 1, dash: '', round: false, x: left, y: bottom }
  let shapes = []
  let line = ''
  let text

  const across = (x) => round(pen.x + x)
  const down = (y) => round(height - pen.y - y)
  const outline = () => {
    const dash = pen.dash && ` stroke-dasharray="${pen.dash}"`
    const ends = pen.round ? ' stroke-linecap="round" stroke-linejoin="round"' : ''
    return `fill="none" stroke="${pen.stroke}" stroke-width="${pen.width}"${dash}${ends}`
  }
  const finish = (style) => {
    if (style) {
      for (const shape of shapes) out.push(`<rect ${shape} ${style}/>`)
      if (line) out.push(`<path d="${line}" ${style}/>`)
    }
    shapes = []
    line = ''
  }
  const show = (parts) => {
    const { family, decode } = fonts[text.font]
    const pieces = parts.map((part, i) => {
      if (typeof part === 'number') return ''
      const shift = typeof parts[i - 1] === 'number' ? round((-parts[i - 1] * text.size) / 1000) : 0
      const letters = escape(decode(part))
      return shift ? `<tspan dx="${shift}">${letters}</tspan>` : letters
    })
    const place = `x="${across(text.x)}" y="${down(text.y)}" font-size="${text.size}" fill="${pen.fill}"`
    out.push(`<text class="${family}" ${place}>${pieces.join('')}</text>`)
  }

  const operators = {
    q: () => kept.push({ ...pen }),
    Q: () => (pen = kept.pop()),
    cm: (a, b, c, d, x, y) => Object.assign(pen, { x: pen.x + x, y: pen.y + y }),
    rg: (...shares) => (pen.fill = ink(...shares)),
    g: (share) => (pen.fill = ink(share)),
    RG: (...shares) => (pen.stroke = ink(...shares)),
    G: (share) => (pen.stroke = ink(share)),
    w: (width) => (pen.width = width),
    d: (dash) => (pen.dash = dash.join(' ')),
    J: (cap) => (pen.round = cap === 1),
    re: (x, y, width, tall) => shapes.push(`x="${across(x)}" y="${down(y + tall)}" width="${width}" height="${tall}"`),
    m: (x, y) => (line += `M${across(x)} ${down(y)}`),
    l: (x, y) => (line += `L${across(x)} ${down(y)}`),
    f: () => finish(`fill="${pen.fill}"`),
    S: () => finish(outline()),
    n: () => finish(),
    BT: () => (text = { x: 0, y: 0 }),
    Tf: (font, size) => Object.assign(text, { font, size }),
    Td: (x, y) => Object.assign(text, { x: text.x + x, y: text.y + y }),
    Tj: (string) => show([string]),
    TJ: (parts) => show(parts),
    BDC: (tag, name) => {
      groups.push('</g>')
      out.push(`<g class="layer" data-layer="${name.slice(1)}">`)
    },
    BMC: () => groups.push(''),
    EMC: () => out.push(groups.pop()),
  }

  let operands = []
  for (const value of read(source)) {
    if (value.word === undefined) {
      operands.push(value)
      continue
    }
    operators[value.word]?.(...operands)
    operands = []
  }
  return out
}
