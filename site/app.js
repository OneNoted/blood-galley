import { editions, load } from './galley.js'
import { openPdf } from './paper.js'
import { tint } from './tint.js'
import { clearExample, readExample, readOwn, saveEdit } from './drafts.js'

const find = (selector) => document.querySelector(selector)
const text = find('#manuscript')
const editor = find('.editor')
const backdrop = find('.lines')
const sheets = find('#sheets')
const facts = find('#facts')
const problems = find('#problems')
const layers = find('#layers')
const picker = find('#example')
const exampleReset = find('#example-reset')
const save = find('#save')
const view = find('#view')
const fontInput = find('#font')
const fontName = find('#font-name')
const fontReset = find('#font-reset')

const MOST_PROBLEMS = 100
const calm = matchMedia('(prefers-reduced-motion: reduce)')
const count = (number, noun) => `${number} ${noun}${number === 1 ? '' : 's'}`
const store = {
  getItem: (key) => localStorage.getItem(key),
  setItem: (key, value) => localStorage.setItem(key, value),
  removeItem: (key) => localStorage.removeItem(key),
}
const EMPTY_PAGE = '# Untitled\n\nStart here.\n'
const originals = new Map([['empty', EMPTY_PAGE]])

let galley
let font
let original = null
let shown = 'loaves'
let edition = 'reading'
let pages = []
let spent = 0
let waiting = 0
let map
let currentLine = 0
const drawings = new WeakMap()

function drawLines(issues = []) {
  const lines = text.value.split('\n')
  const rows = backdrop.children
  while (rows.length > lines.length) rows[rows.length - 1].remove()
  const added = document.createDocumentFragment()
  lines.forEach((line, i) => {
    const row = rows[i] ?? added.appendChild(document.createElement('div'))
    if (row.source !== line) {
      row.source = line
      row.innerHTML = tint(line) || '<br>'
    }
  })
  backdrop.append(added)
  const marked = new Map(issues.filter((issue) => issue.line).map((issue) => [issue.line, issue.severity]))
  for (let i = 0; i < rows.length; i++) {
    const severity = marked.get(i + 1) ?? ''
    if (rows[i].className !== severity) rows[i].className = severity
  }
}

function lineStart(line) {
  let at = 0
  for (let i = 1; i < line; i++) at = text.value.indexOf('\n', at) + 1
  return at
}

function goToLine(wanted, word) {
  const line = Math.min(wanted, backdrop.children.length)
  const start = lineStart(line)
  const end = text.value.indexOf('\n', start) < 0 ? text.value.length : text.value.indexOf('\n', start)
  const found = word ? text.value.slice(start, end).indexOf(word) : -1
  text.focus({ preventScroll: true })
  if (found < 0) text.setSelectionRange(start, end)
  else text.setSelectionRange(start + found, start + found + word.length)
  const row = backdrop.children[line - 1]
  editor.scrollTo({ top: row.offsetTop - editor.clientHeight / 3, behavior: calm.matches ? 'auto' : 'smooth' })
  currentLine = line
  markLine()
}

function reveal(sheet) {
  const box = sheets.getBoundingClientRect()
  const spot = sheet.getBoundingClientRect()
  const visible = spot.top < box.bottom - 60 && spot.bottom > box.top + 60 && spot.left < box.right - 60 && spot.right > box.left + 60
  if (visible) return
  sheets.scrollTo({
    top: sheets.scrollTop + spot.top - box.top - 12,
    left: sheets.scrollLeft + spot.left - box.left - 24,
    behavior: calm.matches ? 'auto' : 'smooth',
  })
}

const seen = new IntersectionObserver(
  (entries) => {
    for (const entry of entries) {
      entry.target.near = entry.isIntersecting
      if (entry.isIntersecting) paint(entry.target)
    }
  },
  { root: sheets, rootMargin: '100%' },
)

async function paint(sheet) {
  const { page } = sheet
  const key = page.key()
  if (sheet.key === key) return
  sheet.key = key
  const marks = await page.paint()
  if (sheet.key !== key) return
  const size = `viewBox="0 0 ${page.width} ${page.height}"`
  sheet.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" ${size}><g class="here"></g>${marks}</svg>`
  drawings.set(sheet, sheet.firstChild)
  markSheet(sheet)
}

function showPages() {
  while (sheets.children.length > pages.length) {
    seen.unobserve(sheets.lastElementChild)
    sheets.lastElementChild.remove()
  }
  pages.forEach((page, i) => {
    let sheet = sheets.children[i]
    if (!sheet) {
      sheet = document.createElement('li')
      sheet.className = 'sheet'
      sheets.append(sheet)
    }
    sheet.page = page
    sheet.style.setProperty('--width', page.width)
    sheet.style.setProperty('--height', page.height)
    const side = i % 2 ? 'back' : 'front'
    const name = edition === 'sheets' ? `Sheet ${(i >> 1) + 1}, ${side}` : `Page ${i + 1} of ${pages.length}`
    sheet.setAttribute('aria-label', name)
    sheet.dataset.name = name
    if (sheet.near) paint(sheet)
    else seen.observe(sheet)
  })
  sheets.dataset.edition = edition
}

function showProblems(report) {
  const items = report.issues.slice(0, MOST_PROBLEMS).map((issue) => {
    const place = [issue.line && `Line ${issue.line}`, issue.page && `page ${issue.page}`].filter(Boolean).join(', ')
    const item = document.createElement(issue.line ? 'button' : 'p')
    item.className = issue.severity
    if (issue.line) {
      item.type = 'button'
      item.onclick = () => {
        goToLine(issue.line)
        revealLine()
      }
    }
    const where = document.createElement('strong')
    where.textContent = place || 'Font'
    item.append(where, ` ${issue.message}`)
    return item
  })
  if (report.issues.length > MOST_PROBLEMS) {
    const rest = document.createElement('p')
    rest.textContent = `and ${report.issues.length - MOST_PROBLEMS} more`
    items.push(rest)
  }
  if (!items.length) {
    const fine = document.createElement('p')
    fine.textContent = 'No mistakes, no warnings'
    items.push(fine)
  }
  const said = items.map((item) => item.textContent).join('\n')
  if (problems.said === said) return
  problems.said = said
  problems.replaceChildren(...items)
}

function offer(pdf) {
  URL.revokeObjectURL(offer.last)
  offer.last = URL.createObjectURL(new Blob([pdf], { type: 'application/pdf' }))
  save.href = offer.last
  view.href = offer.last
  const suffix = { reading: '', proof: '-proof', sheets: '-sheets' }[edition]
  save.download = `${picker.value === 'draft' ? 'manuscript' : picker.value}${suffix}.pdf`
}

function set() {
  waiting = 0
  map = undefined
  const started = performance.now()
  const answer = galley.build(text.value, { font: font?.bytes, edition: editions[edition] })
  spent = performance.now() - started
  const report = answer.report ?? galley.check(text.value, { font: font?.bytes })
  drawLines(report.issues)
  showProblems(report)
  sheets.classList.toggle('stale', !answer.pdf)
  if (!answer.pdf) {
    save.removeAttribute('href')
    view.removeAttribute('href')
    if (!pages.length) sheets.replaceChildren()
    facts.textContent = pages.length ? 'These are the last pages that worked' : 'The pages appear once the mistake is gone'
    return
  }
  pages = openPdf(answer.pdf).pages
  showPages()
  offer(answer.pdf)
  const size = edition === 'sheets' ? count(pages.length / 2, 'sheet') : count(pages.length, 'page')
  const time = spent < 1 ? 'less than 1 ms' : `${Math.round(spent)} ms`
  facts.textContent = `${size}, ${Math.max(1, Math.round(answer.pdf.length / 1000))} KB, set in ${time}`
  if (document.activeElement === text) currentLine = caretLine()
  if (quick()) followLine()
}

function schedule() {
  if (waiting || !galley) return
  waiting = spent < 40 ? requestAnimationFrame(set) : setTimeout(set, spent)
}

function positions() {
  if (edition === 'sheets') return []
  map ??= galley.map(text.value, { font: font?.bytes }).pages ?? []
  return map
}

function markSheet(sheet) {
  const layer = drawings.get(sheet)?.querySelector('.here')
  if (!layer || (currentLine && !quick())) return
  const place = currentLine && positions()[sheet.page.number - 1]
  const bands = []
  for (const run of place?.runs ?? []) {
    const words = run.words.filter((word) => word.line === currentLine)
    if (!words.length) continue
    const left = words[0].x / 1000 - 2
    const right = (words.at(-1).x + words.at(-1).width) / 1000 + 2
    const size = run.size / 1000
    bands.push(`<rect x="${left}" y="${run.baseline / 1000 - size * 0.86}" width="${right - left}" height="${size * 1.16}"/>`)
  }
  layer.innerHTML = bands.join('')
}

function markLine() {
  for (const sheet of sheets.children) markSheet(sheet)
}

const quick = () => spent < 60
const caretLine = () => text.value.slice(0, text.selectionStart).split('\n').length

function followCaret() {
  if (document.activeElement !== text || waiting || !quick()) return
  const line = caretLine()
  if (line === currentLine) return
  currentLine = line
  followLine()
}

function followLine() {
  markLine()
  revealLine()
}

function revealLine() {
  const here = ({ line }) => line === currentLine
  const place = positions().find((page) => page.fields.some(here) || page.runs.some((run) => run.words.some(here)))
  if (place) reveal(sheets.children[place.page - 1])
}

function openPlace(event) {
  const link = event.target.closest('a[data-page]')
  if (link) {
    event.preventDefault()
    reveal(sheets.children[link.dataset.page - 1])
    return
  }
  const sheet = event.target.closest('.sheet')
  if (!sheet?.page || edition === 'sheets' || !getSelection().isCollapsed) return
  const box = sheet.getBoundingClientRect()
  const x = ((event.clientX - box.left) / box.width) * sheet.page.width * 1000
  const y = ((event.clientY - box.top) / box.height) * sheet.page.height * 1000
  const place = positions()[sheet.page.number - 1]
  const run = place?.runs.find((each) => y > each.baseline - each.size && y < each.baseline + each.size * 0.3 && x > each.x - 4000 && x < each.x + each.width + 4000)
  const word = run?.words.find((each) => x < each.x + each.width) ?? run?.words.at(-1)
  const field = place?.fields.find(({ rect: [left, top, width, height] }) => x > left && x < left + width && y > top && y < top + height)
  if (field) goToLine(field.line)
  else if (word?.line) goToLine(word.line, word.text.replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu, ''))
}

function refreshOriginal() {
  const name = picker.value
  const kept = name === 'draft' ? null : readExample(store, name)
  exampleReset.hidden = kept === null || kept !== text.value
}

function replaceText(value) {
  text.value = value
  text.setSelectionRange(0, 0)
  currentLine = 0
  editor.scrollTop = 0
  sheets.scrollTo(0, 0)
  drawLines()
  refreshOriginal()
  if (galley) set()
}

function offerDraft() {
  if (picker.querySelector('[value=draft]')) return
  picker.prepend(new Option('Your own text', 'draft'))
}

async function originalOf(name) {
  if (originals.has(name)) return originals.get(name)
  const answer = await fetch(`examples/${name}.gal`)
  if (!answer.ok) return null
  const value = await answer.text()
  originals.set(name, value)
  return value
}

async function openExample(name) {
  if (name === 'draft') {
    original = null
    shown = name
    replaceText(readOwn(store) ?? '')
    return
  }
  const source = await originalOf(name)
  if (source === null || picker.value !== name) return
  original = source
  shown = name
  const kept = readExample(store, name)
  if (kept === null || kept === source) {
    if (kept !== null) clearExample(store, name)
    replaceText(source)
  } else replaceText(kept)
}

async function useFont(file) {
  const bytes = file && new Uint8Array(await file.arrayBuffer())
  const report = galley.check(text.value, { font: bytes })
  if (file && report.issues.some((issue) => issue.code === 'font')) {
    showProblems(report)
    fontInput.value = ''
    return
  }
  if (font) document.fonts.delete(font.face)
  font = undefined
  if (file) {
    font = { bytes, face: new FontFace('Galley Embedded', bytes) }
    document.fonts.add(await font.face.load())
  } else fontInput.value = ''
  fontName.textContent = file ? file.name : 'Use your own font'
  fontReset.hidden = !file
  for (const sheet of sheets.children) sheet.key = undefined
  set()
}

text.addEventListener('input', () => {
  shown = saveEdit(store, shown, text.value, original)
  if (shown === 'draft') {
    offerDraft()
    original = null
  }
  picker.value = shown
  refreshOriginal()
  drawLines()
  schedule()
})
document.addEventListener('selectionchange', followCaret)
text.addEventListener('selectionchange', followCaret)
picker.addEventListener('change', () => {
  exampleReset.hidden = true
  openExample(picker.value)
})
exampleReset.addEventListener('click', async () => {
  const name = picker.value
  if (name === 'draft') return
  clearExample(store, name)
  await openExample(name)
  picker.focus()
})
fontInput.addEventListener('change', () => useFont(fontInput.files[0]))
fontReset.addEventListener('click', () => useFont())
sheets.addEventListener('click', openPlace)
for (const radio of document.querySelectorAll('[name=edition]')) {
  radio.addEventListener('change', () => {
    edition = radio.value
    layers.hidden = edition !== 'proof'
    sheets.scrollTo(0, 0)
    set()
  })
}
layers.addEventListener('change', (event) => sheets.classList.toggle(`no-${event.target.value}`, !event.target.checked))
for (const leaf of document.querySelectorAll('.leaf')) {
  leaf.setAttribute('aria-pressed', 'false')
  leaf.addEventListener('click', () => leaf.setAttribute('aria-pressed', leaf.getAttribute('aria-pressed') !== 'true'))
}
for (const link of document.querySelectorAll('[data-open]')) {
  link.addEventListener('click', async (event) => {
    event.preventDefault()
    picker.value = link.dataset.open
    find('#edition-pages').click()
    find('.bench').scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' })
    await openExample(link.dataset.open)
    goToLine(Number(link.dataset.line))
    revealLine()
  })
}

const kept = readOwn(store)
if (kept !== null) {
  offerDraft()
  picker.value = 'draft'
  shown = 'draft'
  text.value = kept
} else {
  picker.value = 'loaves'
  original = text.value
  originals.set('loaves', text.value)
}
refreshOriginal()
drawLines()
editor.classList.add('ready')
find('#hint').hidden = false
galley = await load(fetch('galley.wasm'))
set()
