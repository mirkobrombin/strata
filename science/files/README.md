# strata.science.files

Reads and writes whole files on Linux, macOS and Windows, for programs that use `strata.science`.

```text
dependency strata.science ^0.8.0 registry foundation
dependency strata.science.files ^0.8.0 registry foundation
```

```foundation
package depth

import strata.science
import strata.science.files

fn main() i32 {
    if !files.SaveText("depths.csv", "place,depth_m\n1,5823\n2,4106\n") { return 1 }
    const words = files.LoadText("depths.csv", 1000) else { return 1 }
    const table = science.ReadTable(words) else { return 1 }
    print(f"${table.Rows} places, the second ${table.At(1, 1)} m deep")
    0
}
```

```text
2 places, the second 4106 m deep
```

| Function | Result |
|---|---|
| `SaveText(path, words)`, `Save(path, bytes)` | False when the file cannot be written. `SaveText` writes the whole text or nothing |
| `LoadText(path, most)`, `Load(path, most)` | Empty when the file is missing or has more than `most` bytes |

## License

MIT OR Apache-2.0
