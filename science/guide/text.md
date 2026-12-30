# Numbers as text

```foundation
package example

import strata.science

fn main() i32 {
    const third = 1.0 / 3.0
    print(science.ShortestText(third))
    print(science.FixedText(third, 4))
    print(science.ShortestText(6.02214076e23))

    const words = ["-12.5e-3", "0.1", "9007199254740993", "12,5"]
    for i in 0..len(words) {
        const value = science.Parse(words[i]) else {
            print(f"${words[i]} is not a number")
            continue
        }
        print(f"${words[i]} is ${science.ShortestText(value)}")
    }
    0
}
```

```text
0.3333333333333333
0.3333
6.02214076e23
-12.5e-3 is -0.0125
0.1 is 0.1
9007199254740993 is 9007199254740992
12,5 is not a number
```

| Name | Result |
|---|---|
| `Parse(words)` | The `f64` closest to a decimal number, up to 700 digits. Between two equally close ones it is the even one. Empty for any other text |
| `ShortestText(value)` | The fewest digits that `Parse` reads as the same `f64` |
| `FixedText(value, digits)` | A number with this many digits after the point, up to 15 |
| `Single(value)` | The closest `f32`, for files and pictures |

The decimal sign is a point. `9007199254740993` is 2⁵³ + 1, which an `f64` cannot hold.
