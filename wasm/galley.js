const decoder = new TextDecoder()
const encoder = new TextEncoder()

export const editions = { reading: 0, proof: 1, sheets: 2 }

export async function load(source) {
  const { instance } = await WebAssembly.instantiateStreaming(source)
  const wasm = instance.exports
  wasm.__wasm_call_ctors?.()

  const place = (bytes) => {
    const at = wasm.blood_alloc(Math.max(bytes.length, 1), 16) >>> 0
    if (!at) throw new Error('out of memory')
    new Uint8Array(wasm.memory.buffer, at, bytes.length).set(bytes)
    return { at, size: bytes.length }
  }
  const release = ({ at, size }) => wasm.blood_free(at, Math.max(size, 1))

  const ask = (call, manuscript, font, room = 1 << 18) => {
    const text = place(encoder.encode(manuscript))
    const face = place(font ?? new Uint8Array())
    try {
      for (;;) {
        const out = place(new Uint8Array(room))
        try {
          const size = call(text.at, text.size, face.at, face.size, out.at, out.size)
          const length = Math.abs(size)
          if (length > room) {
            room = length
            continue
          }
          return { ok: size > 0, bytes: new Uint8Array(wasm.memory.buffer, out.at, length).slice() }
        } finally {
          release(out)
        }
      }
    } finally {
      release(face)
      release(text)
    }
  }
  const json = ({ bytes }) => JSON.parse(decoder.decode(bytes))

  return {
    build(manuscript, { font, edition = editions.reading } = {}) {
      if (!Object.values(editions).includes(edition)) throw new RangeError(`unknown edition ${edition}`)
      const call = (text, textSize, face, faceSize, out, room) => wasm.galley_build(text, textSize, face, faceSize, edition, out, room)
      const answer = ask(call, manuscript, font)
      return answer.ok ? { pdf: answer.bytes } : { report: json(answer) }
    },
    check: (manuscript, { font } = {}) => json(ask(wasm.galley_check, manuscript, font)),
    map(manuscript, { font } = {}) {
      const answer = ask(wasm.galley_map, manuscript, font)
      return answer.ok ? { pages: json(answer) } : { report: json(answer) }
    },
  }
}
