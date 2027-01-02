/* Writes a song as a WAV file, with the same sound as the page and faster than it plays. */
const maths = { sin: Math.sin, cos: Math.cos, tan: Math.tan, exp: Math.exp, log: Math.log, pow: Math.pow, atan2: Math.atan2, sqrt: Math.sqrt, floor: Math.floor, tanh: Math.tanh }

onmessage = ({ data: { bytes, song, rate } }) => {
  const module = new WebAssembly.Module(bytes)
  const env = {}
  for (const { name, kind } of WebAssembly.Module.imports(module)) if (kind === 'function') env[name] = maths[name] ?? (() => 0)
  const g = new WebAssembly.Instance(module, { env }).exports
  g.desk_start(rate)
  /* Without a song it is the example, which ends by itself. */
  if (song) {
    new Uint8Array(g.memory.buffer, g.words(), song.length).set(song)
    g.desk_load(song.length)
    g.desk_do(26, 0, 0, 0)
  } else g.desk_do(24, 1, 0, 0)
  let all = Math.ceil(((song ? g.desk_end() / rate : 200) + 4) * rate / 128) * 128
  const file = new ArrayBuffer(44 + all * 4)
  const view = new DataView(file)
  const samples = new Int16Array(file, 44)
  for (let at = 0; at < all; at += 128) {
    g.desk_make(128)
    const left = new Float32Array(g.memory.buffer, g.desk_left(), 128), right = new Float32Array(g.memory.buffer, g.desk_right(), 128)
    for (let i = 0; i < 128; i++) {
      samples[(at + i) * 2] = Math.round(Math.max(-1, Math.min(1, left[i])) * 32767)
      samples[(at + i) * 2 + 1] = Math.round(Math.max(-1, Math.min(1, right[i])) * 32767)
    }
    if (at % 96000 === 0) {
      postMessage({ share: at / all })
      const shown = new Float32Array(g.memory.buffer, g.desk_report(), 200)[15]
      if (!song && shown < 0.5) { song = true; all = Math.min(all, at + 4 * Math.ceil(rate / 128) * 128) }
    }
  }
  const word = (at, text) => [...text].forEach((letter, i) => view.setUint8(at + i, letter.charCodeAt(0)))
  word(0, 'RIFF'); view.setUint32(4, 36 + all * 4, true); word(8, 'WAVEfmt ')
  view.setUint32(16, 16, true); view.setUint16(20, 1, true); view.setUint16(22, 2, true)
  view.setUint32(24, rate, true); view.setUint32(28, rate * 4, true); view.setUint16(32, 4, true); view.setUint16(34, 16, true)
  word(36, 'data'); view.setUint32(40, all * 4, true)
  const whole = file.slice(0, 44 + all * 4)
  postMessage({ file: whole }, [whole])
}
