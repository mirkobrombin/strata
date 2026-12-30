# Files

`strata.science.files` reads and writes whole files on desktop systems.

```foundation
package example

import strata.science
import strata.science.files

fn main() i32 {
    if !files.SaveText("notes.txt", "depth 5823 m\n") {
        print("cannot write notes.txt")
        return 1
    }
    const words = files.LoadText("notes.txt", 1000) else {
        print("cannot read notes.txt")
        return 1
    }
    print(words)

    const bytes = files.Load("notes.txt", 1000) else { return 1 }
    print(f"${len(bytes)} bytes")
    print(f"${files.LoadText("missing.txt", 1000).IsNone()}")
    0
}
```

```text
depth 5823 m

13 bytes
true
```

| Name | Result |
|---|---|
| `SaveText(path, words)`, `Save(path, bytes)` | False when the file cannot be written. `SaveText` writes the whole text or nothing |
| `LoadText(path, most)`, `Load(path, most)` | Empty when the file is missing or has more than `most` bytes |

`Bytes` is a list of `u8`: `NewBytes()` makes one and `Push` adds a byte.
