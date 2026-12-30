# Records

A record lists what a calculation read, its parameters and its results. Someone else runs the calculation again, and `Differences` tells which lines changed.

```foundation
package example

import strata.science

// A ball falls from a tower.
fn fall(step f64) science.Record {
    var record = science.NewRecord("example.fall", "1.0")
    record.Input("heights.csv", "none", "measured with a tape")
    record.Parameter("step_s", step)
    var heights = science.Zeros(0)
    var height = 55.0
    var speed = 0.0
    while height > 0.0 {
        speed += 9.81 * step
        height -= speed * step
        heights.Push(height)
    }
    record.Fingerprint("heights", heights)
    record.Result("time_s", step * science.Real(len(heights)))
    record
}

fn main() i32 {
    const words = fall(0.01).Text()
    print(words)
    const first = science.ReadRecord(words) else {
        print("a line changed after the record was written")
        return 1
    }
    if science.Differences(first, fall(0.01)) == "" { print("the same digits") }
    print(science.Differences(first, fall(0.02)))
    0
}
```

```text
strata.science record 1
program example.fall 1.0
input heights.csv none measured with a tape
parameter step_s 0.01
result heights sha256:589513fdd8ae39e80d6e7804335dc6d84d721ab777e355df344d79cfc9960492
result time_s 3.35
record sha256:fcaa424e5f346b378787be0f85c82e6289e67a65d4190b5b7c0fca072b8d3387

the same digits
- parameter step_s 0.01
- result heights sha256:589513fdd8ae39e80d6e7804335dc6d84d721ab777e355df344d79cfc9960492
- result time_s 3.35
+ parameter step_s 0.02
+ result heights sha256:bbd5913604a5ffbfcde22c7ce64d3a4870e046626329ee09d57fabf3a99d340f
+ result time_s 3.34

```

| Name | Use |
|---|---|
| `NewRecord(program, version)` | Starts a record |
| `Input(name, fingerprint, source)` | A file that the calculation read, its SHA-256 and where it comes from |
| `Parameter(name, value)`, `Result(name, value)` | A number with all its digits |
| `Note(name, words)` | A text |
| `Fingerprint(name, list)` | The SHA-256 of the bits of a list |
| `ResultFingerprint(name, print)` | The same for results that came in parts |
| `Text()` | The record. Its last line is the SHA-256 of the lines before it |
| `ReadRecord(words)` | Reads a record. Empty when a line changed after it was written |
| `Differences(first, second)` | `-` before a line of the first record alone and `+` before a line of the second alone. Empty when they agree |

The last line finds mistakes in copying. It is no signature: anyone can compute it.
