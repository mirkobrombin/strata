/* The sound, made on the thread of the audio. The page sends what is played and gets reports of what sounds. */
const maths = { sin: Math.sin, cos: Math.cos, tan: Math.tan, exp: Math.exp, log: Math.log, pow: Math.pow, atan2: Math.atan2, sqrt: Math.sqrt, floor: Math.floor, tanh: Math.tanh }

class Desk extends AudioWorkletProcessor {
  constructor({ processorOptions: { bytes, song } }) {
    super()
    const module = new WebAssembly.Module(bytes)
    const env = {}
    for (const { name, kind } of WebAssembly.Module.imports(module)) if (kind === 'function') env[name] = maths[name] ?? (() => 0)
    this.g = new WebAssembly.Instance(module, { env }).exports
    this.g.desk_start(sampleRate)
    if (song) this.load(song)
    this.version = -1
    this.blocks = 0
    this.kept = 0
    this.every = Math.max(1, Math.round(sampleRate * 0.015 / 128))
    this.worst = 0
    this.port.onmessage = ({ data }) => this.hear(data)
  }

  load(song) {
    new Uint8Array(this.g.memory.buffer, this.g.words(), song.length).set(song)
    return this.g.desk_load(song.length)
  }

  hear(data) {
    if (data.song) { this.load(data.song); this.version = -1; this.kept = 0; return }
    for (let i = 0; i < data.length; i += 4) this.g.desk_do(data[i], data[i + 1], data[i + 2], data[i + 3])
    /* A key tells the page when its sound leaves this block. */
    if (data[0] === 0) this.port.postMessage({ sounds: currentTime })
  }

  process(_, [out]) {
    const many = out[0].length
    this.g.desk_make(many)
    const memory = this.g.memory.buffer
    out[0].set(new Float32Array(memory, this.g.desk_left(), many))
    if (out[1]) out[1].set(new Float32Array(memory, this.g.desk_right(), many))
    if (++this.blocks % this.every === 0) {
      const facts = new Float32Array(memory, this.g.desk_report(), 200).slice()
      const report = { facts, at: currentTime }
      if (facts[11] !== this.version && currentTime - this.kept > 0.25) {
        this.version = facts[11]
        this.kept = currentTime
        const size = this.g.desk_keep()
        if (size > 0) report.song = new Uint8Array(memory, this.g.words(), size).slice()
      }
      this.port.postMessage(report)
    }
    return true
  }
}

registerProcessor('desk', Desk)
