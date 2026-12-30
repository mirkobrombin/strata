# The model of the motion

## What goes in

| What | Source |
| --- | --- |
| Places and speeds of 27 bodies and of Apophis on 1 January 2021 | JPL Horizons, DE441, orbit solution 220 of Apophis |
| Masses of the Sun, the planets, the Moon, Pluto and 16 asteroids | Header of DE441 (GM values) |
| J2, J3, J4 of the Earth, J2 of the Sun, J2 and C22 of the Moon, radii | Header of DE441 |
| Speed of light, astronomical unit | Header of DE441 |
| A1 and A2 of Apophis: light pressure and the Yarkovsky effect | JPL SBDB, orbit solution 220 |
| Tide of the Earth raised by the Moon: Love number 0.305, delay 638 s | Neron de Surgy and Laskar (1997), with the formula of Mignard |

Nothing is fitted. No value was changed to come closer to Horizons. The places that Horizons gives after the start are
used in two ways: the page draws them, and the tools compare with them. This package, which calculates the motion,
does not receive them. With a wrong table of Horizons the page writes the same record, digit for digit.

## Effects

| Effect | In the model since |
| --- | --- |
| Newton for 27 bodies, relativity (EIH), J2 of the Earth and the Sun, A1 and A2 | before the first comparison |
| J2 and C22 of the Moon | after the first comparison |
| Tide of the Earth on the Moon | after the first comparison |

The last two came in after I had seen that the Moon was 4.7 km away from Horizons in 2029. They are published effects with
published values, but I looked for them because of that difference. With them the Moon is 0.68 km away, and the closest
distance of Apophis goes from 48 m to 12 m away from Horizons. They stay in the model whether other cases get better or
worse with them.

Left out: the other 327 asteroids of DE441, the finer turning of the Moon, J3 and J4 of the Earth (Apophis: 4 mm).

From here on an effect is written in this file, with its source, before its result is compared with anything.

## How far from Horizons in 2029

Horizons has the closest distance at 38,011.3435 km. The calculated one depends on the day of the start:

| Start | Difference |
| --- | --- |
| 1 January 2021 | +12 m |
| 1 January 2023 | +153 m |
| 1 January 2026 | -39 m |
| 13 April 2029, one day before | +0.5 m |

So the difference is between 1 and 153 m, and the 12 m from 2021 are partly luck: errors with opposite signs cancel.

What I tried to find the cause (`proof cross`, `proof patched`):

- The last digit of the starting states changes the distance by 2 cm. A2 is the same number for all starts. Neither is the cause.
- When the planets start again from JPL every 30 days, the difference is +23 m from 2021 and +8 m from December 2022. So nearly all
  of the 153 m comes from the motion of the planets as I calculate it, and not from the motion of Apophis.
- The planets of DE441 feel 343 asteroids and mine 16. That is my best guess for the rest. I have not tested it.

## Test without looking

This part was written before any data of the cases was fetched.

1. The model stays as it is in the commit that adds this text.
2. Cases: 2012 TC4, which passed the Earth in October 2017, and 3122 Florence, which passed in September 2017. Both were
   followed by many telescopes and by radar.
3. Start: 1 January 2013 (JD 2456293.5 TDB). `tools/states.py` fetches the places and speeds of that one day, and A1 and A2
   if the orbit solution has them.
4. `proof blind FILE 2458119.5` calculates until 1 January 2018. The result is committed.
5. Only then the close approaches of JPL and the places of Horizons for 2017 are fetched and compared. The differences are
   published as they are.

JPL found these orbits with observations of 2017 too. So this tests the calculation of the motion again, on cases that
had no part in choosing the effects.

### Results before the comparison

`results/tc4-blind.csv` and `results/florence-blind.csv`, one row for each approach below 0.1 au. Place and time are those
of the calculation alone. The orbit solution of 2012 TC4 has a push of its own, with the same law as that of Apophis.

### Comparison

Fetched after commit 89c0482, with `tools/blind.py`.

| Case | Calculated | Horizons | Difference | Time | Place at the same time |
| --- | --- | --- | --- | --- | --- |
| 2012 TC4, 12 October 2017 | 50,151.2612 km | 50,151.2199 km | +41 m | +0.007 s | 74 m |
| 3122 Florence, 1 September 2017 | 7,066,521.1559 km | 7,066,521.1854 km | -30 m | -0.015 s | 161 m |

The list of close approaches of JPL has other numbers than Horizons, from the same solutions: 50,151.110 km (3 sigma:
50,151.010 to 50,151.210) and 7,066,521.179 km (7,066,520.449 to 7,066,521.908). For Florence the calculated distance is
inside that range. For 2012 TC4 it is 51 m above it, and Horizons is 10 m above it.
