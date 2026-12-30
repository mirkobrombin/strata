# Python and C

A package becomes a shared library. `extern c fn` with a name after `as` makes a function that C, Python, R, Julia and Fortran can call.

```foundation
package example

import strata.science

/// The exact sum of a list.
extern c fn Sum(values *const f64, count usize) f64 as example_sum {
    // SAFETY: The caller gives as many numbers as it says.
    unsafe { return science.Total(science.CopyNumbers(values, count)) }
}

/// The SHA-256 of a list. The caller gives the text back with free.
extern c fn Print(values *const f64, count usize) *u8 as example_print {
    // SAFETY: The caller gives as many numbers as it says.
    unsafe {
        var print = science.NewFingerprint()
        print.AddNumbers(science.CopyNumbers(values, count))
        return science.GiveText(print.Text())
    }
}
```

The `foundation.package` of a library has two more lines:

```text
native_library c
native_name example
```

```sh
foundation build . --library shared -o library
```

## Python

`ctypes` comes with Python. NumPy arrays and lists both work.

<!-- file sums.py -->
```python
import ctypes

library = ctypes.CDLL("library/lib/libexample.so")
numbers = ctypes.POINTER(ctypes.c_double)
library.example_sum.argtypes = [numbers, ctypes.c_size_t]
library.example_sum.restype = ctypes.c_double
library.example_print.argtypes = [numbers, ctypes.c_size_t]
library.example_print.restype = ctypes.c_void_p

values = [1e16, 1.0, -1e16, 0.1]
block = (ctypes.c_double * len(values))(*values)
print(library.example_sum(block, len(values)))

at = library.example_print(block, len(values))
print(ctypes.string_at(at).decode())
ctypes.CDLL(None).free(ctypes.c_void_p(at))
```

```sh
python3 sums.py
```

```text
1.1
5ce1aab61ec5d30a37b5991d6ce354c826ee76c95288b5c8e932e683719f52c5
```

For a NumPy array `a` of `float64` the block is `a.ctypes.data_as(numbers)`.

## C

<!-- file sums.c -->
```c
#include "example.h"
#include <stdio.h>

int main(void) {
    const double values[] = {1e16, 1.0, -1e16, 0.1};
    printf("%.17g\n", example_sum(values, 4));
    return 0;
}
```

```sh
cc sums.c -Ilibrary/include -Llibrary/lib -lexample -Wl,-rpath,library/lib -o sums
./sums
```

```text
1.1000000000000001
```

| Name | Use |
|---|---|
| `CopyNumbers(from, count)`, `CopyBytes(from, count)`, `CopyText(from)` | Copies what the caller owns |
| `GiveText(words)` | A new C text. The caller gives it back with `free` |

[demos/tsunami/python/tsunami.py](../../demos/tsunami/python/tsunami.py) runs a whole calculation from Python.
