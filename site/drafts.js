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

function remove(storage, key) {
  try {
    storage.removeItem(key)
  } catch {}
}

export function readOwn(storage) {
  const value = read(storage, OWN)
  return value ? value : null
}

export function readExample(storage, name) {
  const value = read(storage, EXAMPLE + name)
  return value ? value : null
}

export function clearExample(storage, name) {
  remove(storage, EXAMPLE + name)
}

export function saveEdit(storage, source, value, original = null) {
  if (source === 'draft') {
    if (value) write(storage, OWN, value)
    else remove(storage, OWN)
    return 'draft'
  }
  if (!value || value === original) {
    clearExample(storage, source)
    return source
  }
  if (readOwn(storage) === null) {
    write(storage, OWN, value)
    return 'draft'
  }
  write(storage, EXAMPLE + source, value)
  return source
}
