# Model

## Data

| Value | Source |
| --- | --- |
| Positions and speeds of 27 bodies and of Apophis on 1 January 2021 | JPL Horizons, DE441, orbit solution 220 of Apophis |
| Masses of the Sun, the planets, the Moon, Pluto and 16 asteroids | DE441 (GM values) |
| J2, J3, J4 of the Earth, J2 of the Sun, J2 and C22 of the Moon, radii | DE441 |
| Speed of light, astronomical unit | DE441 |
| A1 and A2 of Apophis: light pressure and the Yarkovsky effect | JPL SBDB, orbit solution 220 |
| Tide raised by the Moon: Love number 0.305, delay 638 s | Neron de Surgy and Laskar (1997), formula of Mignard |

All values are used as published. Positions after the start are read by the comparison tools and by the drawing on the page.
With a wrong table of Horizons the page saves the same record, digit for digit.

## Forces

| Force | In the model since commit |
| --- | --- |
| Newton for 27 bodies, relativity (EIH), J2 of the Earth and the Sun, A1 and A2 | 1b5f357 |
| J2 and C22 of the Moon, tide raised by the Moon | 9a18d3c |

The second group was added after the first comparison with Horizons. The Moon went from 4.69 km to 0.68 km from Horizons in April
2029, the closest distance of Apophis from 48 m to 12 m.

Left out: 327 asteroids of DE441, the finer turning of the Moon, J3 and J4 of the Earth (4 mm for Apophis).

## Method

Gauss-Radau integration of order 15 with variable steps (Everhart 1985, Rein and Spiegel 2015, step size of Pham, Rein and
Spiegel 2024). Only `+ - * /`, square roots and `science.math`, so the digits are the same on every processor.

Tests with a known solution are in `tests/known.fn`: the equation of Kepler, the power of the error, energy and momentum of the 27
bodies, the perihelion of Mercury, the plane of a satellite around a flattened Earth.

## Apophis, 13 April 2029

Horizons has the closest distance at 38,011.3435 km.

| Start | Command | Difference |
| --- | --- | --- |
| 1 January 2021 | `proof record` | +12 m |
| 1 January 2023 | `proof from data/2023.csv` | +153 m |
| 1 January 2026 | `proof from data/2026.csv` | -39 m |
| 13 April 2029, one day before | `proof from data/2029.csv` | +0.5 m |

Sources of the difference:

| Change | Command | Closest distance |
| --- | --- | --- |
| Last digit of the starting positions of 2023 | `proof cross data/2023.csv` | 2 cm |
| Planets started again from JPL every 30 days, from 2021 | `proof patched FILES` | +23 m from Horizons |
| The same from December 2022 | `proof patched FILES` | +8 m from Horizons |

Most of the 153 m comes from the calculated paths of the planets. The effect of the 327 missing asteroids on them is not measured.

## 2012 TC4 and Florence, 2017

Start on 1 January 2013 with `tools/states.py`, flight with `proof blind FILE 2458119.5`, comparison with `tools/blind.py`. The model
was fixed in commit 90343ae, the results are those of commit 89c0482, and the published values were fetched after both.

| Closest approach | Calculated | Horizons | Difference | JPL list, 3 sigma |
| --- | --- | --- | --- | --- |
| 2012 TC4, 12 October 2017 | 50,151.261 km | 50,151.220 km | +41 m, +0.007 s | 50,151.010 to 50,151.210 km |
| 3122 Florence, 1 September 2017 | 7,066,521.156 km | 7,066,521.185 km | -30 m, -0.015 s | 7,066,520.449 to 7,066,521.908 km |

The orbit solutions of JPL include observations of 2017.

## Solar eclipses

| Value | Source |
| --- | --- |
| Sun: 959.63 seconds of arc at one astronomical unit | Auwers (1891), used in the eclipse tables of NASA |
| Moon: 0.272281 of the radius of the Earth for totality, 0.272488 for the partial phases | Espenak and Meeus, NASA/TP-2006-214141 |
| Ground: ellipsoid WGS 84, sea level | |
| Pole: precession IAU 2006, 16 largest waves of the nutation IAU 2000B | Capitaine et al. (2003), McCarthy and Luzum (2003) |
| Delta T on 8 April 2024: 69.2006 s, from UT1-UTC = -0.0166 s, measured | IERS, finals.data IAU 2000 |

Light travel time is included. Limits: the edge of the Moon is a circle, the air does not bend the light, the centre of mass of the
Moon is taken as the centre of its disc, the movement of the pole over the ground (10 m) is left out.

### 8 April 2024

Start on 1 January 2021. Command: `proof eclipse 2024`. It gives the moment and place of the greatest eclipse, the duration and width
there, the central line every ten minutes, and the times in Mazatlan, Dallas, Indianapolis, Cleveland, Montreal
and New York. This section and
the program are committed before the result, and the result before the comparison with the values of NASA.
