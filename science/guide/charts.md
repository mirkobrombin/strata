# Charts

`Chart` makes an SVG file with two axes, their units and a legend.

```foundation
package example

import science.math
import strata.science
import strata.science.files

fn main() i32 {
    // The temperature of a cup, six invented measures and how far the thermometer may be wrong.
    const count usize = 61
    var time = science.Zeros(count)
    var exact = science.Zeros(count)
    var low = science.Zeros(count)
    var high = science.Zeros(count)
    for i in 0..count {
        time[i] = science.Real(i)
        exact[i] = 20.0 + 65.0 * math.Exp(-time[i] / 24.0)
        low[i] = exact[i] - 1.5
        high[i] = exact[i] + 1.5
    }
    const when = [0.0, 10.0, 20.0, 30.0, 45.0, 60.0]
    const measured = [84.6, 63.5, 47.9, 39.2, 30.4, 25.7]

    var chart = science.NewChart("A cup of tea in a room at 20 °C", 720.0, 400.0, false)
    chart.HorizontalAxis("Time", "min", 0.0, 60.0)
    chart.VerticalAxis("Temperature", "°C", 0.0, 100.0)
    chart.Band("range of the thermometer", time, low, high)
    chart.Line("exponential", time, exact)
    chart.Points("measured", when, measured)
    chart.Annotation("half", 16.6)

    if !files.SaveText("tea.svg", chart.Svg()) {
        print("cannot write tea.svg")
        return 1
    }
    0
}
```

<!-- picture tea.svg -->
![Temperature of a cup of tea over an hour, with the measures and the range of the thermometer](tea.svg)

| Name | Use |
|---|---|
| `NewChart(title, width, height, dark)` | An empty chart. The size is in pixels |
| `HorizontalAxis(name, unit, low, high)`, `VerticalAxis(…)` | Names an axis and sets what it covers. The unit of a plain number is `1` |
| `LogarithmicHorizontal()`, `LogarithmicVertical()` | Equal distances for equal factors. They come before the first line |
| `Line(name, across, upright)` | A line. A NaN interrupts it |
| `Points(name, across, upright)` | Dots |
| `Band(name, across, low, high)` | The space between two lines |
| `Annotation(name, across)` | A vertical line with a name |
| `Svg()` | The text of the file |

The colours come from the palette of M. Okabe and K. Ito, whose neighbours stay apart for readers who confuse some colours.
