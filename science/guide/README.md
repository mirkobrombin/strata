# strata.science

A package for [Foundation](https://lang.foundation), a compiled programming language. It is for calculations whose results go into a paper, a report or
another program: numbers with units, exact sums, tables, charts, and a record that another person can check on another computer. Python and C can call
a calculation written with it.

Install the [Foundation SDK](https://lang.foundation/getting-started/), then add both packages to the `foundation.package` of your project:

```text
dependency strata.science ^0.7.0 registry foundation
dependency strata.science.files ^0.7.0 registry foundation
```

`strata.science` compiles for desktop systems and for WebAssembly. `strata.science.files` reads and writes files on desktop systems.

| Task | Names | Page |
|---|---|---|
| Write a first calculation with a table, a chart and a record | | [first.md](first.md) |
| Give units to numbers | `Quantity`, `Of`, `Per`, `Times` | [units.md](units.md) |
| Add numbers without rounding between them | `ExactSum`, `Total` | [sums.md](sums.md) |
| Read and write numbers as text | `Parse`, `ShortestText`, `FixedText` | [text.md](text.md) |
| Read and write CSV files | `Table`, `ReadTable`, `NewTable` | [tables.md](tables.md) |
| Read and write files | `files.Load`, `files.LoadText`, `files.Save`, `files.SaveText` | [files.md](files.md) |
| Draw charts as SVG files | `Chart`, `NewChart` | [charts.md](charts.md) |
| Write NetCDF files | `NetCdf`, `NewNetCdf` | [netcdf.md](netcdf.md) |
| Record a calculation and compare it with another run | `Record`, `ReadRecord`, `Differences` | [records.md](records.md) |
| Get the same digits on every system | `Fingerprint`, `science.math` | [digits.md](digits.md) |
| Call a calculation from Python or C | `CopyNumbers`, `CopyText`, `GiveText` | [python.md](python.md) |

[demos/tsunami](../../demos/tsunami) uses all of them: it computes the tsunamis of 11 March 2011 and 27 February 2010 over the Pacific.

## Limits

- Numbers are `f64`. There is no arithmetic with more digits.
- Calculations run on the processor. There is no support for graphics cards or for MPI.
- NetCDF files can be written and not read. HDF5 and NetCDF-4 are missing.
- A CSV table holds only numbers and empty fields.

## Checking this guide

`python3 check.py` compiles and runs every program of these pages and compares what it prints with the text below it. It needs `foundationc` and `cc` in the path.
`python3 check.py units.md` checks one page.
