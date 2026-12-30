# How I compute the tsunami and how I compare it

I write each decision here before I see what it does at the buoys. The history of this file shows when.

## What the calculation reads

- The heights of the sea floor and the land: ETOPO 2022, NOAA.
- The rupture: the finite fault of the USGS, product usp000hvnu, "Preliminary, Version 1", of 17 October 2018. The USGS made it from
  seismic waves. It used no buoy and no tide gauge.
- The names and the places of the buoys, to know where to write the level.
- Constants of physics.

It never reads a measurement of the sea. The records are in `records`, and only the comparison opens them. A test gives the program
its inputs and nothing else, and the result must be the same.

I do not fit any value to the buoys. An addition to the model is physics that others have published, with values from the literature. I
write it here before I run it, and it stays also when it makes the comparison worse.

## The first result

I computed it on 30 December 2026, before this file: cells of 10 arc-minutes, coasts as walls at the shore, friction with a Manning number of
0.025, each rectangle of the rupture with its own start and duration, and the horizontal motion of slopes counted as in Tanioka and Satake (1996).
The levels and the comparison are in `results/first`. The median error of the first wave is 1.03 times the record, and that of three hours is
1.29. A flat sea would get 1. I saw this result, and the reflections from the coast in it, before I chose the additions below.

## The additions

I run each one alone on top of the first result, and then all together. The last model has all of them.

1. Flooding. A cell of land gets wet when the water next to it is higher, and it can dry again. The drag of the ground then follows the depth of
   the moment where the water is less than 100 metres deep. Without flooding it keeps the depth at rest, and at least 10 metres. The
   land moves with the rupture too.
2. A finer grid near the source: cells of a fifth of the size, in the box around the centers of the rectangles of the rupture, 6 degrees larger on
   each side. The two grids exchange water in both directions at each step.
3. A finer ocean: 5 arc-minutes instead of 10, and 1 near the source.
4. The effects that shallow-water equations leave out: the water is compressible and denser at depth, the Earth yields under its weight, gravity
   changes with the moved mass, and short waves are slower. I correct the phase of the level at each buoy as in Watada, Kusumoto and Satake, Journal of Geophysical
   Research 119, 4287 to 4310, 2014. I check the speeds against their published curve first. I show each buoy with and without this correction.

The Manning number stays 0.025. It is the usual value for the sea floor in this kind of model, and I do not try others.

The first result counted the move of the ground up to longitude 156 east. All later runs use a rule that fits any rupture: the box around the
centers of the rectangles, 8 degrees larger on each side. I repeat the first run with it, and the additions are compared with that one.

## The laboratory cases

`known` compares the solver with a solitary wave on a beach and with one around a conical island, from the benchmarks of NOAA. The beach has a
known solution without friction. For the island the Manning number is 0.01, that of smooth concrete. My first run of the island had no
friction, and the root mean square error of the runup was 39, 19 and 10 percent for the three wave heights with cells of 2.5 cm.

## The rupture

The ground rises in each step by what each rectangle does in that step, with the start and the duration that the USGS gives for it. The whole rupture
takes 204 seconds. The displacement is that of Okada (1985) in a uniform elastic Earth.

The place of a rectangle is the latitude, longitude and depth that the USGS file states as its center. I checked this with the earthquakes of Tohoku
2011, Iquique 2014 and Illapel 2015: the USGS puts the start of each rupture in the middle of a rectangle, and that rectangle has exactly the
latitude, longitude and depth of the start.

The USGS also published the displacement of the ground on a coarse grid. Mine differs from it by 12 percent for Tohoku and Iquique and by 34 percent for
Illapel. If I move all rectangles together, by 4 to 7 km, 1.4 percent or less is left. The move goes up the slope and against the strike in all three, but it is not
the same part of a rectangle. I do not know how the USGS made that grid, so I keep the places in the file and I do not use the grid.

## How I compare

For each buoy with a record in the minutes of the first wave:

- The record is the residual that NOAA gives, which is the measured level without the tide that NOAA fitted, minus its mean in the 12 hours before
  the earthquake.
- First crest: the first level that is the highest for the next 12 minutes and at least half of the highest one in the 90 minutes from the
  start of the search. The search starts when the computed level passes 1 cm, and in the record 20 minutes before the computed arrival.
- Arrival: the minute after the last one before that crest with a level below a quarter of it.
- Height: the computed crest over the one in the record.
- Error of the first wave: root mean square of the difference from 30 minutes before the computed arrival to 60 minutes after it, over the root
  mean square of the record in the same minutes.
- Shape of the first wave: the same error after the computed level is shifted in time by what makes it smallest, up to 40 minutes.
- Error of three hours: as the error of the first wave, to 180 minutes after the arrival.

The tables have every buoy, also when the first wave is less than four times the noise of the record. They then say so.

## The blind test

When the model is ready I freeze it: one commit, with the fingerprint of the result. Then I compute the tsunami of Chile of 27 February 2010 with the same
program and the same values. Until that commit I do not download or look at the records of 2010. I publish the result as it comes out.
