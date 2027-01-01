import test from 'node:test'
import assert from 'node:assert/strict'
import { clearExample, readExample, readOwn, saveEdit } from '../site/drafts.js'

function memory(initial = {}) {
  const values = new Map(Object.entries(initial))
  return {
    getItem: (key) => (values.has(key) ? values.get(key) : null),
    setItem: (key, value) => values.set(key, value),
    removeItem: (key) => values.delete(key),
    values,
  }
}

const LOVES = 'Five loaves, original'

test('an existing stored manuscript stays the own text when an example is edited', () => {
  const storage = memory({ manuscript: 'My own manuscript' })
  assert.equal(saveEdit(storage, 'loaves', 'Five loaves, edited', LOVES), 'loaves')
  assert.equal(readOwn(storage), 'My own manuscript')
  assert.equal(readExample(storage, 'loaves'), 'Five loaves, edited')
})

test('an empty page is kept apart from the own text', () => {
  const storage = memory({ manuscript: 'First document' })
  assert.equal(saveEdit(storage, 'empty', 'Second document', 'Empty page'), 'empty')
  assert.equal(readOwn(storage), 'First document')
  assert.equal(readExample(storage, 'empty'), 'Second document')
})

test('edits that match the original or are empty are not stored', () => {
  const storage = memory({ manuscript: 'First document', 'example:empty': 'Second document' })
  assert.equal(saveEdit(storage, 'empty', 'Empty page', 'Empty page'), 'empty')
  assert.equal(readExample(storage, 'empty'), null)
  assert.equal(saveEdit(storage, 'empty', 'Another edit', 'Empty page'), 'empty')
  assert.equal(saveEdit(storage, 'empty', '', 'Empty page'), 'empty')
  assert.equal(readExample(storage, 'empty'), null)
})

test('the stored edit can be cleared for the original', () => {
  const storage = memory({ manuscript: 'First document', 'example:empty': 'Second document' })
  clearExample(storage, 'empty')
  assert.equal(readExample(storage, 'empty'), null)
  assert.equal(readOwn(storage), 'First document')
})

test('typing with no stored own text makes it the own text', () => {
  const storage = memory()
  assert.equal(saveEdit(storage, 'loaves', 'Started here', LOVES), 'draft')
  assert.equal(readOwn(storage), 'Started here')
  assert.equal(readExample(storage, 'loaves'), null)
  assert.equal(saveEdit(storage, 'loaves', 'One character more', LOVES), 'loaves')
  assert.equal(readOwn(storage), 'Started here')
  assert.equal(readExample(storage, 'loaves'), 'One character more')
})

test('an empty stored own text counts as none', () => {
  const storage = memory({ manuscript: '' })
  assert.equal(readOwn(storage), null)
  assert.equal(saveEdit(storage, 'loaves', 'Five loaves, edited', LOVES), 'draft')
  assert.equal(readOwn(storage), 'Five loaves, edited')
  assert.equal(readExample(storage, 'loaves'), null)
  assert.equal(saveEdit(storage, 'draft', ''), 'draft')
  assert.equal(readOwn(storage), null)
  assert.equal(storage.values.has('manuscript'), false)
})

test('subsequent edits of the own text replace only the own text', () => {
  const storage = memory({ manuscript: 'Old', 'example:empty': 'Elsewhere' })
  assert.equal(saveEdit(storage, 'draft', 'New'), 'draft')
  assert.equal(readOwn(storage), 'New')
  assert.equal(readExample(storage, 'empty'), 'Elsewhere')
})

test('stored examples come back and unknown or empty ones do not', () => {
  const storage = memory({ 'example:keeper': 'Keeper edit', 'example:dawn': '' })
  assert.equal(readExample(storage, 'keeper'), 'Keeper edit')
  assert.equal(readExample(storage, 'dawn'), null)
  assert.equal(readExample(storage, 'loaves'), null)
})

test('storage errors do not stop editing', () => {
  const broken = {
    getItem() {
      throw new Error('blocked')
    },
    setItem() {
      throw new Error('blocked')
    },
    removeItem() {
      throw new Error('blocked')
    },
  }
  assert.equal(readOwn(broken), null)
  assert.equal(readExample(broken, 'loaves'), null)
  clearExample(broken, 'loaves')
  assert.equal(saveEdit(broken, 'loaves', 'Text', LOVES), 'draft')
})
