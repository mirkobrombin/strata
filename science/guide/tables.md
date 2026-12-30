# CSV tables

`Table` holds columns of `f64` with names. This program reads a file, adds a column and writes the result.

<!-- file water.csv -->
```csv
# Water at one atmosphere.
temperature_c,density_kg_m3
0,999.84
10,999.70
20,
30,995.65
```

```foundation
package example

import std.text
import strata.science
import strata.science.files

fn main() i32 {
    const words = files.LoadText("water.csv", 1000000) else {
        print("cannot read water.csv")
        return 1
    }
    const water = science.ReadTable(words) else {
        print("water.csv is not a table of numbers")
        return 1
    }
    var out = science.NewTable("temperature_c,volume_l_kg", water.Rows)
    out.Notes = text.Copy(water.Notes)
    for row in 0..water.Rows {
        out.Set(0, row, water.At(0, row))
        out.Set(1, row, 1000.0 / water.At(1, row))
    }
    print(out.Text())

    const density = water.Column("density_kg_m3")
    print(f"${len(density)} rows, the first ${science.ShortestText(density[0])}")
    0
}
```

```text
# Water at one atmosphere.
temperature_c,volume_l_kg
0,1.0001600256040966
10,1.000300090027008
20,
30,1.0043690051725005

4 rows, the first 999.84
```

| Name | Use |
|---|---|
| `ReadTable(words)` | Reads a CSV text. Empty when a row has too few or too many fields, or a field that is not a number |
| `NewTable(names, rows)` | A table of zeros. `names` has commas between the names |
| `table.At(column, row)`, `table.Set(column, row, value)` | One number |
| `table.Column(name)` | The numbers of a column. A name that is missing ends the program |
| `table.Find(name)`, `table.Name(column)` | Where a column is, and its name |
| `table.Notes` | The lines that begin with `#`, before the names |
| `table.Text()` | The CSV text. Every number has the digits that give the same `f64` again |

An empty field is a NaN, and a NaN becomes an empty field.
