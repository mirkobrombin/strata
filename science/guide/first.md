# A first calculation

A stone falls in air. Its drag grows with the square of the speed, and its final speed is 50 m/s. The program goes on in steps of 0.05 s, compares them with the
exact solution and writes three files.

<!-- example ../examples/first/src/main.fn -->
```foundation
package science.example

import science.math
import strata.science
import strata.science.files

// A stone falls with the drag of the air. The program compares its steps with the exact solution, and writes a table, a
// chart and a record that anyone can recalculate.
fn main() i32 {
    const gravity = science.Of<science.Per<science.Per<science.Metre, science.Second>, science.Second>>(9.80665)
    const limit = science.Of<science.Per<science.Metre, science.Second>>(50.0)
    const step = science.Seconds(0.05)
    const steps usize = 400

    var table = science.NewTable("time_s,speed_m_s,exact_m_s", steps + 1)
    table.Notes = "A stone that falls with drag. Its final speed is 50 m/s.\n"
    var speed = science.Of<science.Per<science.Metre, science.Second>>(0.0)
    for turn in 0..steps {
        const share = speed.Ratio(limit)
        speed = speed.Plus(science.MultiplyRate(gravity, step).Scale(1.0 - share * share))
        const time = step.Scale(science.Real(turn + 1))
        table.Set(0, turn + 1, time.Value)
        table.Set(1, turn + 1, speed.Value)
        table.Set(2, turn + 1, limit.Value * math.Tanh(gravity.Value * time.Value / limit.Value))
    }

    const time = table.Column("time_s")
    const found = table.Column("speed_m_s")
    const exact = table.Column("exact_m_s")
    var worst = 0.0
    for row in 0..table.Rows {
        const error = math.Hypot(found[row] - exact[row], 0.0)
        if error > worst { worst = error }
    }

    var chart = science.NewChart("Speed of a stone that falls with drag", 720.0, 400.0, false)
    chart.HorizontalAxis("Time", "s", 0.0, 20.0)
    chart.VerticalAxis("Speed", "m/s", 0.0, 60.0)
    chart.Line("exact", time, exact)
    chart.Line("in steps of 0.05 s", time, found)

    var record = science.NewRecord("science.example", "0.6.0")
    record.Parameter("step_s", step.Value)
    record.Parameter("final_speed_m_s", limit.Value)
    record.Fingerprint("speed", found)
    record.Result("largest_error_m_s", worst)

    if !files.SaveText("fall.csv", table.Text()) { return 1 }
    if !files.SaveText("fall.svg", chart.Svg()) { return 1 }
    if !files.SaveText("fall.record", record.Text()) { return 1 }
    print(record.Text())
    0
}
```

```sh
foundation build . -o fall
```

```sh
./fall
```

```text
strata.science record 1
program science.example 0.6.0
parameter step_s 0.05
parameter final_speed_m_s 50
result speed sha256:6020658d6a5a84e3e92efe87ecfe9aac3274dd42df5d1a35f83348934e019131
result largest_error_m_s 0.09048029041669992
record sha256:2daf7a3fe9a4e0c9d03db98fc74fd51861dcade5399837a291051cf027ed95bc

```

| File | Content |
|---|---|
| `fall.csv` | Time, computed speed and exact speed, one row for each step |
| `fall.svg` | A chart of both speeds |
| `fall.record` | Parameters, the largest error and the fingerprint of the speeds |

`files.SaveText` writes a whole file or none of it.
