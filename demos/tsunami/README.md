# Tsunami of 11 March 2011

A calculation of the tsunami over the Pacific, from the rupture of the USGS to the levels at 35 deep-ocean buoys of NOAA. It runs on the desktop and in a
browser, with the same digits. [METHOD.md](METHOD.md) has the equations, the inputs and the measures.

## Heights

```sh
mkdir -p build/etopo build/near
python3 -I tools/etopo.py build/etopo build/etopo5.i16
python3 -I tools/cut.py build/etopo5.i16 build/pacific5.i16
python3 -I tools/near.py build/near build/japan1.i16 134 151 29 47
```

ETOPO 2022 of NOAA. The other inputs are in `data`: `fault.csv` (USGS), `stations.csv` (NOAA) and `speed4km.csv`.

## Calculation

```sh
cd run
foundationc build . -o ../build/run --cpu x86-64-v3 --native-link m
cd ..
build/run build/pacific5.i16 build/japan1.i16 data 5 26 flood+near build/tohoku.csv 8
```

The arguments are the two files of heights, the folder with the other inputs, arc-minutes of a cell, hours, additions (`none`, `flood`, `near` or
`flood+near`), the output and the number of parts. It writes:

| File | Content |
|---|---|
| `tohoku.csv` | Level at each buoy, one row for each minute |
| `tohoku.csv.corrected` | The same levels with the phase correction |
| `tohoku.csv.record` | Inputs, parameters and results with their SHA-256 |
| `tohoku.csv.pictures` | Levels of the ocean every 4 minutes, highest level and arrival, for the page |

## Comparison

```sh
python3 -I tools/compare.py build/tohoku.csv.corrected records/tohoku.csv records/tohoku-noise.csv table.csv
python3 -I tools/stages.py results/*.csv
python3 -I tools/study.py records/tohoku.csv build/tohoku.csv.corrected
tools/inputs build/run build/pacific5.i16 build/japan1.i16
```

`compare.py` makes the tables in `results`, `stages.py` their medians and `study.py` the errors as in MacInnes and others, 2013. `inputs` runs the program in a
sandbox with its five input files.

## Laboratory

```sh
cd known
foundationc build . -o ../build/known --native-link m
../build/known > ../build/laboratory.csv
python3 -I ../tools/island.py ../build/laboratory.csv
```

## Page

```sh
tools/page build/page build/pacific5.i16 build/japan1.i16 build/etopo5.i16 build/tohoku.csv
python3 -m http.server -d build/page
```

## Python

[python/tsunami.py](python/tsunami.py) calls the same program from Python through its C interface.
