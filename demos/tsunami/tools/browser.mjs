// browser.mjs PROGRAM HEIGHTS NEAR DATA LEVELS.csv MINUTES ADDITIONS PARTS: runs the WebAssembly program of the page in Node with the ocean cut into parts, and
// compares every level at the buoys with those that the native program wrote. Exit code 1 when one bit differs.
import { readFileSync } from 'node:fs'
const [program, heights, near, data, levels, minutes, additions, parts] = process.argv.slice(2)
const { instance: { exports: c } } = await WebAssembly.instantiate(readFileSync(program), { env: new Proxy({}, { get: (_, name) => () => { throw new Error(`the program stopped at ${name}`) } }) })
const lend = bytes => { const at = c.room(bytes.length + 1); new Uint8Array(c.memory.buffer).set(bytes, at); new Uint8Array(c.memory.buffer)[at + bytes.length] = 0; return at }
const files = [heights, near, `${data}/fault.csv`].map(name => readFileSync(name))
const at = files.map(lend)
const all = Array.from({ length: +parts }, (_, which) => c.open(at[0], files[0].length, at[1], files[1].length, at[2], +minutes, additions.includes('flood'), additions.includes('near'), which, +parts))
const rows = text => text.trim().split('\n').filter(line => line[0] !== '#').slice(1).map(line => line.split(',').map(Number))
const places = rows(readFileSync(`${data}/stations.csv`, 'utf8')), known = rows(readFileSync(levels, 'utf8'))
const size = c.tell(all[0], 4), turns = Math.round(60 / c.tell(all[0], 0))
const edge = part => new Float64Array(c.memory.buffer, c.edge(part), size)
let different = 0, compared = 0
const start = performance.now()
for (const row of known.slice(1)) {
  for (let turn = 0; turn < turns; turn++) {
    for (let i = 1; i < all.length; i++) {
      c.give(all[i - 1], 1); const up = edge(all[i - 1]).slice()
      c.give(all[i], 0); const down = edge(all[i]).slice()
      edge(all[i]).set(up); c.take(all[i], 0)
      edge(all[i - 1]).set(down); c.take(all[i - 1], 1)
    }
    for (const part of all) c.advance(part)
  }
  places.forEach(([, latitude, longitude], i) => {
    const level = all.map(part => c.level(part, latitude, longitude)).find(value => value === value)
    compared++; if (!Object.is(level, row[i + 1]) && !(Number.isNaN(row[i + 1]) && level === undefined)) different++
  })
}
console.log(`${compared} levels, ${different} different, ${((performance.now() - start) / 1000).toFixed(1)} s`)
process.exit(different ? 1 : 0)
