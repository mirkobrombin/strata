# Units

`Quantity<U>` is a number with the unit `U`. The unit is a type: the compiler reads it, and while the program runs a quantity is one `f64`.

```foundation
package example

import strata.science

struct Pascal {}

fn main() i32 {
    const distance = science.Kilometres(8350.0)
    const time = science.Hours(9.5)
    const speed = science.Divide(distance, time)
    print(f"speed ${science.FixedText(speed.Value, 1)} m/s")

    // Metres per second for some seconds are metres.
    const hour = science.MultiplyRate(speed, science.Hours(1.0))
    print(f"in one hour ${science.FixedText(science.ToKilometres(hour), 1)} km")

    // The square root of square metres are metres.
    const side = science.SquareRoot(science.Multiply(science.Metres(3.0), science.Metres(12.0)))
    print(f"side ${science.FixedText(side.Value, 1)} m")

    const pressure = science.Of<Pascal>(101325.0)
    print(f"twice the pressure ${science.FixedText(pressure.Plus(pressure).Value, 0)} Pa")
    0
}
```

```text
speed 244.2 m/s
in one hour 878.9 km
side 6.0 m
twice the pressure 202650 Pa
```

| Name | Result |
|---|---|
| `Metres`, `Kilometres` | A length in metres |
| `Seconds`, `Minutes`, `Hours`, `Days` | A time in seconds |
| `Kilograms` | A mass |
| `Radians`, `Degrees` | An angle in radians |
| `Of<U>(value)` | A number with the unit `U` |
| `a.Plus(b)`, `a.Minus(b)`, `a.Greater(b)` | Both have the same unit |
| `a.Scale(number)` | The same unit |
| `a.Ratio(b)` | A number: how many times `b` fits in `a` |
| `Divide(a, b)` | `Per<A, B>` |
| `Multiply(a, b)`, `Square(a)` | `Times<A, B>`, `Times<A, A>` |
| `MultiplyRate(rate, b)` | `Per<A, B>` times `B` is `A` |
| `DivideByRate(a, rate)` | `A` over `Per<A, B>` is `B` |
| `SquareRoot(a)` | `Times<A, A>` gives `A` |

The base units are `Metre`, `Second`, `Kilogram`, `Kelvin`, `Ampere`, `Mole`, `Candela`, `Radian` and `One`. An empty struct makes a new unit, as `Pascal` above.

## Wrong units

This program does not compile:

<!-- fails FDN2011 -->
```foundation
package example

import strata.science

fn main() i32 {
    const wrong = science.Metres(3.0).Plus(science.Seconds(2.0))
    print(science.FixedText(wrong.Value, 1))
    0
}
```

## Limits

The compiler compares the written form of a unit. `Times<Metre, Second>` and `Times<Second, Metre>` are two different units, and `Times<Per<Metre, Second>, Second>`
does not become `Metre` by itself: `MultiplyRate` does that step. `Of<U>(quantity.Value)` changes the written form.
