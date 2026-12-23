import { cp, mkdir, readdir } from 'node:fs/promises'
import { editions, load } from '../wasm/galley.js'
import { openPdf } from './paper.js'
import { tint } from './tint.js'

const [target] = Bun.argv.slice(2)
const root = new URL('..', import.meta.url).pathname
const wasm = new Response(Bun.file(`${target}/galley.wasm`), { headers: { 'content-type': 'application/wasm' } })
const galley = await load(wasm)

const example = (name) => Bun.file(`${root}/examples/${name}.gal`).text()
const escape = (text) => text.replace(/[&<>"]/g, (char) => `&#${char.charCodeAt(0)};`)

const MARGIN = 4
const span = (range) => {
  const [first, last = first] = range.split('-').map(Number)
  return [first, last]
}

async function pagesOf(name, edition = editions.reading) {
  const { pdf, report } = galley.build(await example(name), { edition })
  if (report) throw new Error(`${name}: ${report.issues[0].message}`)
  return openPdf(pdf).pages
}

async function svg(page, { top = 0, bottom = page.height, label } = {}) {
  const view = `viewBox="0 ${top} ${page.width} ${bottom - top}" width="${page.width}" height="${bottom - top}"`
  return `<svg xmlns="http://www.w3.org/2000/svg" ${view} role="group" aria-label="${label}">${await page.paint({ links: false })}</svg>`
}

const drawnLine = /<text class="\w+" x="([\d.]+)" y="([\d.]+)"[^>]*>(.*?)<\/text>/g

async function compare(name) {
  const source = await example(name)
  const { pages, report } = galley.map(source)
  if (report) return
  for (const page of openPdf(galley.build(source).pdf).pages) {
    const found = (await page.paint()).matchAll(drawnLine)
    const drawn = new Set(Array.from(found, ([, x, y, line]) => `${x} ${y} ${line.replace(/<[^>]+>/g, '')}`))
    for (const { x, baseline, words } of pages[page.number - 1].runs) {
      const line = `${x / 1000} ${baseline / 1000} ${escape(words.map((word) => word.text).join(' '))}`
      if (!drawn.has(line)) throw new Error(`${name}, page ${page.number}: the preview lacks "${line}"`)
    }
  }
}

const fragments = {
  async manuscript(name) {
    return escape(await example(name))
  },
  async sheets(name) {
    const pages = await pagesOf(name)
    const sheets = pages.map(async (page) => {
      const drawing = await svg(page, { label: `Page ${page.number} of ${pages.length}` })
      return `<li class="sheet" style="--width:${page.width};--height:${page.height}">${drawing}</li>`
    })
    return (await Promise.all(sheets)).join('\n')
  },
  async lines(name, ...ranges) {
    const lines = (await example(name)).split('\n')
    const chosen = ranges.map(span).map(([first, last]) => lines.slice(first - 1, last).join('\n').trim())
    return chosen.join('\n\n').split('\n').map(tint).join('\n')
  },
  async crop(name, number, top, bottom) {
    const pages = await pagesOf(name)
    return svg(pages[number - 1], { top, bottom, label: `Part of page ${number} as Galley sets it` })
  },
  async result(name, number, ...ranges) {
    const spans = ranges.map(span)
    const place = galley.map(await example(name)).pages[number - 1]
    const here = ({ line }) => spans.some(([first, last]) => line >= first && line <= last)
    const areas = [...place.boxes, ...place.fields].filter(here).map(({ rect: [, top, , height] }) => [top, top + height])
    const lines = place.runs.filter(here).map(({ baseline, size }) => [baseline - size, baseline + size / 3])
    const edges = [...areas, ...lines].flat().map((edge) => edge / 1000)
    return fragments.crop(name, number, Math.floor(Math.min(...edges)) - MARGIN, Math.ceil(Math.max(...edges)) + MARGIN)
  },
  async side(name, number) {
    const pages = await pagesOf(name, editions.sheets)
    return svg(pages[number - 1], { label: '' })
  },
}

async function fill(html) {
  const parts = await Promise.all(
    html.split(/\{\{(.+?)\}\}/).map((part, i) => {
      if (i % 2 === 0) return part
      const [kind, ...rest] = part.split(' ')
      return fragments[kind](...rest)
    }),
  )
  return parts.join('')
}

await mkdir(`${target}/examples`, { recursive: true })
await cp(`${root}/wasm/galley.js`, `${target}/galley.js`)
for (const name of await readdir(`${root}/examples`)) {
  if (!name.endsWith('.gal')) continue
  await compare(name.slice(0, -4))
  await cp(`${root}/examples/${name}`, `${target}/examples/${name}`)
}
for (const name of await readdir(`${root}/site`)) {
  if (name === 'build.js' || name === 'index.html') continue
  await cp(`${root}/site/${name}`, `${target}/${name}`, { recursive: true })
}
await Bun.write(`${target}/index.html`, await fill(await Bun.file(`${root}/site/index.html`).text()))
