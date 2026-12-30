# The same digits on every system

An `f64` operation has one result in IEEE 754, so addition, multiplication, division and the square root agree everywhere. Digits change for these reasons:

| Reason | Use |
|---|---|
| `sin`, `exp` and the others of the system library round in their own way | `science.math` |
| A sum in parts or in another order | `ExactSum`, [sums.md](sums.md) |
| Numbers printed with too few digits | `ShortestText`, [text.md](text.md) |
| A multiplication and an addition rounded once by the compiler | Foundation rounds both |

`Fingerprint` makes a SHA-256 of the bits of the results. Two systems agree when they print the same 64 characters.

```foundation
package example

import science.math
import strata.science

fn main() i32 {
    // One planet around the sun with an eccentricity of 0.2, 100000 steps.
    var x = 1.0
    var y = 0.0
    var east = 0.0
    var north = math.Sqrt(0.8)
    const step = 0.001
    var fingerprint = science.NewFingerprint()
    for i in 0..100000 {
        const far = math.Hypot(x, y)
        const pull = -step / (far * far * far)
        east += x * pull
        north += y * pull
        x += east * step
        y += north * step
        fingerprint.AddNumber(math.Atan2(y, x))
    }
    print(f"x ${science.ShortestText(x)}")
    print(f"y ${science.ShortestText(y)}")
    print(f"angles sha256:${fingerprint.Text()}")
    0
}
```

```text
x 0.9300396915777831
y -0.3279259770476753
angles sha256:61d55ce33b3b76380ff929f2a88bdfd1d6750d4c5bd75185d4ad3111d57b76d3
```

| Name | Use |
|---|---|
| `NewFingerprint()` | A fingerprint of nothing |
| `AddNumber(value)`, `AddNumbers(list)` | Adds bits of numbers. Every NaN counts as the same one |
| `AddText(words)`, `AddByte(value)`, `AddBytes(list)` | Adds a text or bytes |
| `Text()` | 64 hexadecimal digits |

`science.math` has `Sqrt`, `Sin`, `Cos`, `Tan`, `Asin`, `Acos`, `Atan`, `Atan2`, `Exp`, `Log`, `Pow`, `Hypot`, `Sinh`, `Cosh`, `Tanh` and others.

## Finding a difference

The fingerprint tells that two runs differ. Write the numbers with `Table.Text()` on both systems and compare the files: the first line that differs is the first
number that changed.
