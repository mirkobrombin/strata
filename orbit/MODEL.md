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

## Apophis until 2089

`proof cloud 10000 2027` flies 10,000 orbits from 1 January 2021 to 31 December 2089. The first is solution 220 of JPL, the others are
drawn from its covariance of eight values: six for the orbit, A1 and A2 (JPL SBDB). The normal deviates come from MRG32k3a (L'Ecuyer
1999) with the seed 2027 and the method of Box and Muller. `tools/cloud.py` compares the closest places with the JPL list of close
approaches below 0.5 au, result in `demos/apophis/results/cloud.csv`.

Check of the drawn orbits (`proof orbits 40000 2027`, `tools/spread.py`): deviations 0.998 to 1.005 times those of the covariance,
correlations within 0.006.

| Closest place | Median | 99.73% of the orbits | JPL list, 3 sigma |
| --- | --- | --- | --- |
| 13 April 2029 | 38,011.348 km | 38,007.967 to 38,014.557 km | 38,008.181 to 38,014.737 km |
| 27 March 2036 | 46.332 million km | 46.204 to 46.455 | 46.212 to 46.461 |
| 24 August 2044 | 12.006 million km | 11.801 to 12.200 | 11.814 to 12.211 |
| 20 April 2051 | 6.215 million km | 5.979 to 6.456 | 5.970 to 6.444 |
| 16 September 2066 | 10.358 million km | 9.515 to 11.265 | 9.518 to 11.264 |
| 7 April 2087 | 14.315 million km | 13.904 to 14.558 | 14.006 to 14.647 |

In the 23 approaches of the list from 2028 to 2088, the deviation is 0.989 to 1.025 times that of the list and the median lies 0.1
deviations from its value. The pass of 2029 turns 1 km of uncertainty into 41,000 km in 2036 and 289,000 km in 2066.

The closest place of any of the orbits after 2029 is 5.94 million km, in 2051. In 2068 every orbit stays more than 182 million
km away (`proof between 17166 17532 10000 2027`, looked at once a day). NASA excludes an impact for at least 100 years (March 2021).

Limits: every orbit meets the same planets, whose positions have no uncertainty in the calculation.

## Saved results

The pages of `demos/apophis` and `demos/eclipse` open `saved.txt`: the polynomials of the paths around the event with all their
digits, and `record.txt`. Every number, chart and place on the ground is worked out from them. The orbits of the planets before April
2029 are drawn from places in whole km, one every eight days. `tools/calculate` makes both files. The button Calculate repeats the
calculation from 1 January 2021 in a worker and compares its record and its numbers with the saved ones.

| Calculation | Instructions in V8 | Fingerprint |
| --- | --- | --- |
| Apophis | 20.6 billion | 54b2fdd5 |
| Eclipse of 2027 | 38.7 billion | fedf2ef0 |

The fingerprints are equal in Chromium, Firefox and WebKit on Linux. The version in a record is the one of the calculation and stays 0.6.0
as long as the results are the same.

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

Start on 1 January 2021. Program in commit 4da6cf0, result in commit 9b6de03, NASA values fetched after both. Result:
`results/eclipse-2024.csv` in `demos/eclipse` (`proof eclipse 2024`), central line every two minutes: `results/path-2024.csv`
(`proof path 2024 69.2006`). The result has a Sun of 695,989.6 km, rounded from the angle. With the angle itself every totality is
0.002 s longer.

| Greatest eclipse | Calculated | NASA (Espenak) |
| --- | --- | --- |
| Time | 18:18:29.3 TT | 18:18:29.0 TT |
| Place, delta T of 70.6 s | 25.289 N, 104.141 W | 25.287 N, 104.138 W |
| Totality | 267.98 s | 268.1 s |
| Width | 197.5 km | 197.5 km |

| Comparison | Difference |
| --- | --- |
| 90 places of the central line with the Sun above 20 degrees, NASA (`tools/eclipse.py`) | place 0.61 km on average, 1.41 km at most; totality -0.12 s on average, -0.20 s at most |
| All 98 places | place 0.93 km on average, 23.3 km at most, where the Sun rises and the shadow is long; totality -0.45 s at most |
| Contacts in six towns, with the Sun and the Moon of Horizons (`tools/contacts.py`) | 0.02 to 0.18 s, at the edge of the band in Montreal 0.33 s |

NASA used the ephemerides VSOP87 and ELP2000-85. Horizons uses DE441. Contact times measured by observers were not found.

A Sun of 959.95 seconds of arc, as recent measurements suggest, makes the greatest totality 1.6 s shorter.

### 2 August 2027

The same program, with delta T of 69.26 s (USNO prediction, error 0.41 s): `results/eclipse-2027.csv`, `results/path-2027.csv`.

| Greatest eclipse | Calculated | NASA (Espenak) |
| --- | --- | --- |
| Time | 10:07:50.0 TT | 10:07:49.4 TT |
| Totality | 382.5 s | 382.6 s |
| Width | 257.6 km | 257.7 km |

| Comparison | Difference |
| --- | --- |
| 96 places of the central line with the Sun above 20 degrees, NASA, delta T of 71.7 s | place 0.84 km on average, 1.77 km at most; totality -0.09 s on average, -0.18 s at most |
| Edges of the band and central line, 101 places each, NASA (`tools/limits.py`) | distance from the line 0.34 km on average, 0.82 km at most |
| All 102 places | place 1.02 km on average, 8.6 km at most |
| Contacts in six towns, with the Sun and the Moon of Horizons and its delta T of 68.954 s | 0.01 to 0.32 s, at the edge of the band in Malaga 0.55 s |

Totality in Luxor: 380.5 s. In Cadiz: 174.5 s. A Sun of 959.95 seconds of arc makes it 1.6 s shorter in Luxor and 2.2 s in Cadiz.

An error of 0.41 s in delta T moves the band by 0.17 km to the east or west.
