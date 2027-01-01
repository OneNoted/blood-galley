import test from 'node:test'
import assert from 'node:assert/strict'
import { readExample, readOwn, saveEdit } from '../site/drafts.js'

function memory(initial = {}) {
  const values = new Map(Object.entries(initial))
  return {
    getItem: (key) => (values.has(key) ? values.get(key) : null),
    setItem: (key, value) => values.set(key, value),
    values,
  }
}

test('an existing stored manuscript stays the own text when an example is edited', () => {
  const storage = memory({ manuscript: 'My own manuscript' })
  assert.equal(saveEdit(storage, 'loaves', 'Five loaves, edited'), 'loaves')
  assert.equal(readOwn(storage), 'My own manuscript')
  assert.equal(readExample(storage, 'loaves'), 'Five loaves, edited')
})

test('an empty page is kept apart from the own text', () => {
  const storage = memory({ manuscript: 'First document' })
  assert.equal(saveEdit(storage, 'empty', 'Second document'), 'empty')
  assert.equal(readOwn(storage), 'First document')
  assert.equal(readExample(storage, 'empty'), 'Second document')
})

test('typing with no stored own text makes it the own text', () => {
  const storage = memory()
  assert.equal(saveEdit(storage, 'loaves', 'Started here'), 'draft')
  assert.equal(readOwn(storage), 'Started here')
  assert.equal(readExample(storage, 'loaves'), null)
  assert.equal(saveEdit(storage, 'loaves', 'One character more'), 'loaves')
  assert.equal(readOwn(storage), 'Started here')
  assert.equal(readExample(storage, 'loaves'), 'One character more')
})

test('subsequent edits of the own text replace only the own text', () => {
  const storage = memory({ manuscript: 'Old', 'example:empty': 'Elsewhere' })
  assert.equal(saveEdit(storage, 'draft', 'New'), 'draft')
  assert.equal(readOwn(storage), 'New')
  assert.equal(readExample(storage, 'empty'), 'Elsewhere')
})

test('stored examples come back and unknown ones do not', () => {
  const storage = memory({ 'example:keeper': 'Keeper edit' })
  assert.equal(readExample(storage, 'keeper'), 'Keeper edit')
  assert.equal(readExample(storage, 'dawn'), null)
})

test('storage errors do not stop editing', () => {
  const broken = {
    getItem() {
      throw new Error('blocked')
    },
    setItem() {
      throw new Error('blocked')
    },
  }
  assert.equal(readOwn(broken), null)
  assert.equal(readExample(broken, 'loaves'), null)
  assert.equal(saveEdit(broken, 'loaves', 'Text'), 'draft')
})
