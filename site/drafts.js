const OWN = 'manuscript'
const EXAMPLE = 'example:'

function read(storage, key) {
  try {
    return storage.getItem(key)
  } catch {
    return null
  }
}

function write(storage, key, value) {
  try {
    storage.setItem(key, value)
  } catch {}
}

export function readOwn(storage) {
  return read(storage, OWN)
}

export function readExample(storage, name) {
  return read(storage, EXAMPLE + name)
}

export function saveEdit(storage, source, value) {
  if (source === 'draft' || readOwn(storage) === null) {
    write(storage, OWN, value)
    return 'draft'
  }
  write(storage, EXAMPLE + source, value)
  return source
}
