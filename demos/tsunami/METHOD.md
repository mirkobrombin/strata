# Method

Tsunami of 11 March 2011, computed over the Pacific and compared with deep-ocean buoys.

## Inputs

- Sea floor and land: ETOPO 2022, NOAA, 60 arc-seconds, averaged to the cells of each grid. A cell is sea when at least half of it is below sea
  level.
- Rupture: finite fault of the USGS, product usp000hvnu, "Preliminary, Version 1", 17 October 2018, inverted from seismic waves. 325 rectangles,
  each with its slip, start and duration. The rupture lasts 204 seconds.
- Buoys: name, latitude and longitude, NOAA.
- Phase speeds for the correction below: Sandanbata, Watada, Ho and Satake, 2021.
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
- Slowness of the ocean: table of Sandanbata and others, Geophysical Journal International 226, 1975 to 1985, 2021.
- Slowness of the calculation: dispersion relation of the grid, at 100 places along the way.
- The mean and the frequencies outside of the table or above the limit of the grid are removed. The last two hours fade out before the transform.

The tables give each buoy with and without the correction.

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

1. Final model in one commit, with the fingerprint of its result.
2. Download of the source and the buoy records of the tsunami of Chile of 27 February 2010.
3. Same program, same values. The result is published as computed.

## Accuracy of the parts

- Displacement: table 2 of Okada (1985) to its last digit. Against the coarse displacement grid that the USGS publishes for the same rupture: 12 percent
  root mean square difference, 1.4 percent after a shift of all rectangles by 3.8 km. The rectangles stay at the centers stated in the source file.
- Solitary wave on a beach, NOAA benchmark: runup 2.9 percent below the known solution with 40 cells per depth.
- Solitary waves around a conical island, NOAA benchmark, Manning number 0.01: `results/laboratory.csv`.
- Finer grid inside a coarser one: echo of 0.7 percent of the crest, volume conserved to 1e-12.
- Phase correction: 5.6 percent root mean square difference from the example that Watada and others publish, 142 percent before the correction.
