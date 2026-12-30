# NetCDF files

`NetCdf` writes the classic format with 64-bit offsets. Python, R, MATLAB, Panoply and the tools of Unidata read it. The names of the attributes follow the CF
conventions, version 1.8.

```foundation
package example

import science.math
import strata.science
import strata.science.files

fn main() i32 {
    var north = science.Zeros(37)
    var east = science.Zeros(72)
    for i in 0..len(north) { north[i] = science.Real(i) * 5.0 - 90.0 }
    for i in 0..len(east) { east[i] = science.Real(i) * 5.0 }

    // The sun at noon of 20 March, in watts per square metre at the top of the air.
    var sun = science.Zeros(len(north) * len(east))
    for row in 0..len(north) {
        for column in 0..len(east) {
            const degree = 0.017453292519943295
            const height = math.Cos(north[row] * degree) * math.Cos((east[column] - 180.0) * degree)
            sun[row * len(east) + column] = 1361.0 * height if height > 0.0 else 0.0
        }
    }

    var file = science.NewNetCdf("Sunlight on 20 March")
    file.Note("source", "strata.science")
    const latitude = file.Axis("latitude", "degrees_north", "latitude", north)
    const longitude = file.Axis("longitude", "degrees_east", "longitude", east)
    file.Variable("sunlight", "W m-2", "sunlight at the top of the air", [latitude, longitude], sun)

    if !files.Save("sunlight.nc", file.Bytes()) {
        print("cannot write sunlight.nc")
        return 1
    }
    0
}
```

| Name | Use |
|---|---|
| `NewNetCdf(title)` | An empty file |
| `Note(name, words)` | An attribute of the whole file, such as `source`, `references` or `history` |
| `Axis(name, units, meaning, values)` | A dimension with its coordinates. Returns the number that `Variable` needs |
| `Variable(name, units, meaning, axes, values)` | Numbers over some axes. The last axis runs fastest |
| `Bytes()` | The bytes of the file |

A time axis has units such as `seconds since 2011-03-11 05:46:24`. Numbers are stored as `f64`, and a NaN is a missing value.

## Reading the file in Python

<!-- needs scipy -->
```python
from scipy.io import netcdf_file

with netcdf_file("sunlight.nc", mmap=False) as file:
    print(file.title.decode(), file.variables["sunlight"].shape)
    print(file.variables["sunlight"][18, 36], file.variables["sunlight"].units.decode())
```

```text
Sunlight on 20 March (37, 72)
1361.0 W m-2
```
