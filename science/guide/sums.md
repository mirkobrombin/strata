# Sums

An `f64` keeps 53 bits, so an addition usually rounds. A list added in another order, or in parts by several threads, gives other last digits. `ExactSum` keeps all the
bits of what it adds and rounds once, when `Value` reads it.

```foundation
package example

import strata.science

fn main() i32 {
    const values = [1.0e16, 1.0, -1.0e16, 0.1]
    var plain = 0.0
    for value in values { plain += value }
    print(f"with rounding ${science.ShortestText(plain)}")
    print(f"exact sum     ${science.ShortestText(science.Total(values))}")

    var first = science.NewExactSum()
    var second = science.NewExactSum()
    for i in 0..len(values) {
        if i % 2 == 0 { first.Add(values[i]) } else { second.Add(values[i]) }
    }
    second.Join(first)
    print(f"in two parts  ${science.ShortestText(second.Value())}")
    0
}
```

```text
with rounding 0.1
exact sum     1.1
in two parts  1.1
```

| Name | Use |
|---|---|
| `Total(list)` | The sum of a list, rounded once |
| `NewExactSum()` | An empty sum |
| `sum.Add(value)`, `sum.AddAll(list)` | Adds one number or all of a list |
| `sum.Join(other)` | Adds another sum, for example the one of another thread |
| `sum.Value()` | The `f64` closest to the sum. Between two equally close ones it is the even one |

After an infinity or a NaN the value is a NaN.

## Several threads

Each thread has its own `ExactSum` and `Join` puts them together. `foundation.worker` runs the parts:

```foundation
package example

import foundation.worker
import strata.science

const terms usize = 1000000

task part(first usize, last usize, $results Sender<science.ExactSum>) void {
    // The terms of 1 / n², whose sum goes to π² / 6.
    var sum = science.NewExactSum()
    for n in first..last {
        const x = science.Real(n)
        sum.Add(1.0 / (x * x))
    }
    discard results.send($sum)
}

task join(parts usize, $results Receiver<science.ExactSum>) void {
    var sum = science.NewExactSum()
    for i in 0..parts {
        const one = results.receive() else { return }
        sum.Join(one)
    }
    print(f"${parts} parts ${science.ShortestText(sum.Value())}")
}

fn add(parts usize) void {
    const pool = worker.NewPool(4)
    const Channel { sender receiver } = channel<science.ExactSum>(8)
    for i in 0..parts {
        const results = sender.clone()
        pool.Start(spawn part(1 + terms * i / parts, 1 + terms * (i + 1) / parts, $results))
    }
    pool.Start(spawn join(parts, $receiver))
    pool.Shutdown()
}

fn main() i32 {
    add(1)
    add(3)
    add(8)
    0
}
```

```text
1 parts 1.6449330668487265
3 parts 1.6449330668487265
8 parts 1.6449330668487265
```
