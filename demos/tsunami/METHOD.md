# Method

Tsunami of 11 March 2011, computed over the Pacific and compared with deep-ocean buoys.

## Inputs

- Sea floor and land: ETOPO 2022, NOAA, 60 arc-seconds, averaged to the cells of each grid. A cell is sea when at least half of it is below sea
  level.
- Rupture: finite fault of the USGS, product usp000hvnu, "Preliminary, Version 1", 17 October 2018, inverted from seismic waves. 325 rectangles,
  each with its slip, start and duration. The rupture lasts 204 seconds.
- Buoys: name, latitude and longitude, NOAA.
- Phase speeds for the correction below: `data/speeds.csv`, computed by `tools/modes.py`. The results of 30 December 2026 have those of Sandanbata,
  Watada, Ho and Satake, 2021.
- Physical constants: WGS 84, Manning number 0.025.

The records of the buoys are in `records`. Only `tools/compare.py` reads them. A test runs the program with the files above and no others.

## Equations

- Shallow water with rotation and friction on the WGS 84 ellipsoid, in the conservative staggered scheme of Stelling and Duinmeijer (2003).
- Displacement of the ground: Okada (1985), uniform elastic half-space. The ground rises in slices of 15 seconds, over a box 8 degrees larger than the
  rupture on each side. The horizontal motion of slopes counts as in Tanioka and Satake (1996).
- Flooding: cells of land get wet and dry again. Where the water is less than 100 metres deep, the friction follows the depth of the moment.
- Grid: 5 arc-minutes, and 1 arc-minute in a box 6 degrees larger than the rupture on each side. The two grids exchange water in both directions at
  each step, and the volume is conserved.
- The sides of the ocean let waves out.

## Phase correction

Compressible and stratified sea water, the elastic Earth and its gravity, and the dispersion of short waves: recipe of Watada, Kusumoto and Satake, Journal
of Geophysical Research 119, 4287 to 4310, 2014. Each frequency of the level at a buoy is delayed by the length of the way times a difference of
slowness.

- Way: great circle from the center of the slip to the buoy, ocean 4 km deep.
- Slowness of the ocean in the frozen model: table of Sandanbata and others, Geophysical Journal International 226, 1975 to 1985, 2021. The table has no
  written license, so `tools/sandanbata.py` downloads it from the authors and checks its SHA-256.
- Slowness of the ocean in the program: next section.
- Slowness of the calculation: dispersion relation of the grid, at 100 places along the way.
- The mean and the frequencies outside of the table or above the limit of the grid are removed. The last two hours fade out before the transform.

The tables give each buoy with and without the correction.

## Phase speeds

`tools/modes.py` computes the tsunami modes of an elastic Earth with gravity under an ocean 4 km deep.

- Equations: spheroidal oscillations, Alterman, Jarosch and Pekeris, 1959.
- Earth: PREM, Dziewonski and Anderson, 1981, anisotropic, with elasticity that depends on the frequency. The deepest kilometre of the ocean takes the place of rock.
- Sea water: UNESCO equation of state of 1980, salinity 35, 0 degrees Celsius.

| Comparison with the tables of the authors | Largest difference in speed |
|---|---|
| Ocean of constant density, 107 orders from 2 to 5000 | 0.004 % |
| Stratified ocean, table of the frozen model | 0.04 % |

The second table has the density of Ho, Satake and Watada, 2017. A difference of 0.04 percent is 34 seconds after 17,000 km. The model was changed after the
freeze, and the table of the medians has both: `5-flood-near-corrected` is the frozen model and `5-flood-near-modes` has these phase speeds.

## Runs

Protocol, fixed on 30 December 2026 before the runs from 2 on:

1. First result: 10 arc-minutes, coasts as walls, no finer grid. Files in `results/first`.
2. The same with the box of 8 degrees for the displacement. The next four are compared with this one.
3. Flooding.
4. Finer grid near the rupture, a fifth of the cell size.
5. Ocean at 5 arc-minutes.
6. Phase correction.
7. All of them: the final model.

Each addition uses published physics with values from the literature. No value is fitted to the buoys, and an addition stays when it makes the
comparison worse.

## Measures

- Record: residual of NOAA, which is the level minus the fitted tide, minus its mean in the 12 hours before the earthquake.
- First crest: the first level that is the highest for the next 12 minutes and at least half of the highest one in the 90 minutes from the
  start of the search. The search starts when the computed level passes 1 cm, and in the record 20 minutes before the computed arrival.
- Arrival: the minute after the last one before that crest with a level below a quarter of it.
- Height: computed crest over recorded crest.
- Error of the first wave: root mean square of the difference from 30 minutes before the computed arrival to 60 minutes after it, over the
  root mean square of the record in the same minutes. A flat sea has 1.
- Shape: the same error after the shift in time, up to 40 minutes, that makes it smallest.
- Error of three hours: the same error to 180 minutes after the arrival.

All buoys with a record in the minutes of the first wave are in the tables. A mark says when the first wave is below four times the noise.

## Blind test

The final model has cells of 5 arc-minutes, 1 arc-minute near the rupture, flooding and the phase correction. Its result for 2011 is in `results/tohoku.record`:
levels at the buoys sha256:eef6a576bd7cce0f7c4eb4ad2488b4070906fe8f1bc2d63d4f56ca04b2bc2aa2.

The commit that adds this section freezes `src`, `run`, the table of Sandanbata and others and `tools/compare.py`. After it, in this order:

1. Finite fault of the USGS for the earthquake of Chile of 27 February 2010, 06:34:11 UTC: the product that the event page shows.
2. Places of the buoys from the page of NOAA on the event, with `tools/places.py`, and heights of ETOPO 2022 around the rupture.
3. `run` with the arguments of 2011: 5 arc-minutes, 26 hours, flood+near. The result goes into a commit.
4. Records of the buoys, `tools/buoys.py` and `tools/compare.py` as for 2011. The tables are published as computed.

Runs for 2010, 30 December 2026: restarts of the computer ended the first two, which started at 10:54 and 11:23, before they wrote a result. The third one
started at 11:29 from the beginning, with the same program and the same inputs. No records of the buoys had been downloaded.

Result for 2010: `results/chile.record` and `results/chile-levels.csv`,
levels at the buoys sha256:85c7ae38c2d6f71d57ad275ee1d0cee056de57625c149c0d244f8dc4fa092538.

| Median of the buoys | 2011 | 2010 |
|---|---|---|
| Buoys | 33 | 27 |
| Arrival, minutes after the record | -1 | -2 |
| First crest, computed over recorded | 1.11 | 0.94 |
| Error, first wave | 0.60 | 0.78 |
| Error, three hours | 0.80 | 0.86 |
| Error, first wave, after the best shift | 0.48 | 0.67 |

Tables: `results/5-flood-near-corrected.csv` and `results/2010-5-flood-near-corrected.csv`. `2010-5-flood-near-modes.csv` has the phase speeds of
`tools/modes.py`.

- Not in the table of 2010: 21418, 46408, 52404 and 55023 have less than 45 minutes of record in the minutes of the first wave, and 46402 has no level above zero.
- First wave below four times the noise: 46403, 46410, 51425, 55013 and 55015.
- 16 of the 32 records of 2010 are those that the buoys sent by satellite, with one level every 15 minutes outside of an event.
- At 52401, 52402, 52403, 52405 and 55015 the difference of arrival is 20 minutes, the limit of the search in the record.
- `tools/buoys.py` and `tools/compare.py` changed after the records arrived: the first one reads the names of the files of 2010, and the second one
  needs a level above zero for a first wave, because it failed at 46402. The tables of 2011 are the same as before.

## Accuracy of the parts

- Displacement: table 2 of Okada (1985) to its last digit. Against the coarse displacement grid that the USGS publishes for the same rupture: 12 percent
  root mean square difference, 1.4 percent after a shift of all rectangles by 3.8 km. The rectangles stay at the centers stated in the source file.
- Solitary wave on a beach, NOAA benchmark: runup 2.9 percent below the known solution with 40 cells per depth.
- Solitary waves around a conical island, NOAA benchmark, Manning number 0.01: see below.
- Finer grid inside a coarser one: echo of 0.7 percent of the crest, volume conserved to 1e-12.
- Phase correction: 5.6 percent root mean square difference from the example that Watada and others publish, 142 percent before the correction.

## Conical island

Benchmark problem 6 of the National Tsunami Hazard Mitigation Program (NTHMP): Briggs and others, 1995, waves of 0.045, 0.091 and 0.181 of the depth, 24 places
around the island. The benchmark gives these heights as measured half a wave before the island. The records of its gauges 1 to 4 give 0.0445, 0.0874
and 0.1792. Manning number 0.01, cells of 2.5 cm.

Limit for the runup in the laboratory: 20 percent, Synolakis and others, OAR PMEL-135, 2007. The NTHMP workshop report of 2012 proposes 10 percent (table 1-6)
and makes the wave of 0.045 optional.

Two definitions of the error, both root mean squares of the difference at the 24 places:

- First definition: water level at the shore, over the root mean square of the measured runup.
- NTHMP, formula 1: highest ground that got wet, over the range of the measured runup. In use since 30 December 2026, because the limit and the errors of
  the other programs have this definition. The change came after the first result for 0.045 was above 20 percent.

| Program | 0.045 | 0.091 | 0.181 |
|---|---|---|---|
| Limit, OAR PMEL-135 | 20 % | 20 % | 20 % |
| This model, NTHMP definition | 23.4 % | 17.5 % | 9.7 % |
| Within the limit | no | yes | yes |
| This model, first definition | 37.7 % | 18.1 % | 10.0 % |
| Alaska | 17 % | 25 % | 8 % |
| ATFM | 13 % | 22 % | 15 % |
| BOSZ | 17 % | 13 % | 5 % |
| FUNWAVE | 17 % | 16 % | 10 % |
| GeoClaw | 24 % | 24 % | 17 % |
| MOST | 14 % | 13 % | 11 % |
| NEOWAVE | 24 % | 18 % | 11 % |
| SELFE | 14 % | 11 % | 10 % |

With cells of 5 cm the NTHMP definition gives 15.6, 22.7 and 15.2 percent. `results/laboratory.csv` has the runup at each place, and `tools/island.py` computes the errors from it.

The rows from Alaska on are table 1-10 of the workshop report. Its text gives the wave of 0.091 as 0.096 in that table.

## Other computations of the event of 2011

`tools/study.py` gives the errors as in table 2 of MacInnes, Gusman, LeVeque and Tanioka, 2013: 480 levels, one every 15 seconds, over the same root for a flat sea.
The start is 15 minutes before the arrival, because the study says "just before the tsunami arrived". The values for a flat sea are within 1 percent of the
study. Its simulation 2 has the USGS rupture of March 2011 with rectangles of 25 by 20 km, and this one the version of October 2018 with
rectangles of 25 by 16.6 km. `results/study.csv` has the numbers.

## Hashes of the commits

The table of phase speeds has no written license, so I removed its file from the history before the first release. The commits
from there on have new hashes. Their authors, dates, messages and all other files are the same.

| Commit | Before | Now |
| --- | --- | --- |
| Model frozen | ef1249f | 49add2c |
| Result for 2010, before the records | 02ff115 | c454081 |
| Comparison with the records | 7a31413 | ec7146d |
