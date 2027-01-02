# strata.science

Numbers with units, exact sums, random numbers, CSV tables, SVG charts, NetCDF files and records of a calculation, for
[Foundation](https://lang.foundation). It compiles for desktop systems and for WebAssembly.

```text
dependency strata.science ^0.8.0 registry foundation
```

```foundation
package speed

import strata.science

fn main() i32 {
    const way = science.Metres(100.0)
    const time = science.Seconds(9.58)
    const speed = science.Divide(way, time)
    print(f"${science.FixedText(speed.Value, 2)} m/s")

    var record = science.NewRecord("speed", "1.0.0")
    record.Parameter("way_m", way.Value)
    record.Parameter("time_s", time.Value)
    record.Result("speed_m_s", speed.Value)
    print(record.Text())
    0
}
```

```text
10.44 m/s
strata.science record 1
program speed 1.0.0
parameter way_m 100
parameter time_s 9.58
result speed_m_s 10.438413361169102
record sha256:368c427e516b77b6c48173c185cd93eea3b35f8522f20beafaaceb77b77c07dd
```

The last line is the SHA-256 of the lines above it. `ReadRecord` and `Differences` compare two records.

The [guide](https://github.com/mirkobrombin/strata/tree/main/science/guide) has a page for each task. `strata.science.files` reads and writes the files.

## License

MIT OR Apache-2.0
