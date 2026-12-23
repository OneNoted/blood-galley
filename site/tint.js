const escape = (text) => text.replace(/[&<>]/g, (char) => `&#${char.charCodeAt(0)};`)
const marks = /\[\[[^\]\s]+\]\]|\[\^[^\]\s]+\]/g

export function tint(line) {
  const command = line.match(/^(@[a-z]+|#{1,2}(?= )|>(?= )|[-+](?= )|---$)/)?.[0] ?? ''
  const rest = escape(line.slice(command.length)).replace(marks, (mark) => `<i>${mark}</i>`)
  const cells = line.startsWith('|') ? rest.replaceAll('|', '<b>|</b>') : rest
  return command ? `<b>${escape(command)}</b>${cells}` : cells
}
