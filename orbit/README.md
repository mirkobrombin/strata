# strata.orbit

Paths of the Sun, the planets, the Moon, Pluto and 16 asteroids from 1 January 2021 on, flights of small bodies through them, and the shadow of the
Moon on the Earth. For [Foundation](https://lang.foundation), on desktop systems and in WebAssembly.

```text
dependency strata.orbit ^0.8.0 registry foundation
dependency strata.science ^0.8.0 registry foundation
```

```foundation
package moon

import strata.orbit
import strata.science

// The distance of the Moon every five days of January 2021.
fn main() i32 {
    const day = 86400.0
    const sky = orbit.NewHeavens(orbit.Usual(), orbit.Laws {}, 30.0 * day, 0.000000001)
    for turn in 0..7 {
        const time = 5.0 * day * f64.From(turn)
        const earth = sky.PlaceAt(3, time)
        const moon = sky.PlaceAt(4, time)
        const apart = orbit.Length(orbit.Triple { X = moon.X - earth.X Y = moon.Y - earth.Y Z = moon.Z - earth.Z })
        print(f"${5 * turn + 1} January: ${science.FixedText(apart, 1)} km")
    }
    0
}
```

```text
1 January: 386476.6 km
6 January: 372271.3 km
11 January: 368320.7 km
16 January: 387049.0 km
21 January: 404160.0 km
26 January: 393388.0 km
31 January: 374444.7 km
```

Positions are in km from the centre of mass of the solar system, axes of the ICRF, speeds in km/s, times in seconds since 1 January 2021, 0 hours TDB.
The numbers of the bodies follow the order of the table in `src/bodies.fn`: 0 is the Sun, 3 the Earth, 4 the Moon.

| Task | Names |
|---|---|
| Paths of the 27 bodies | `NewHeavens`, `Begin`, `Extend`, `PlaceAt`, `SpeedAt` |
| Flight of a small body | `NewBody`, `Fly`, `Closest` |
| Flight of Apophis with a record | `NewFlight`, `Step`, `Rows`, `Record` |
| Orbits that agree with the observations of Apophis | `NewCloud`, `Together`, `FlyTogether` |
| Times of an eclipse at a place, its band | `Shadow`, `At`, `Centre`, `Edges`, `Width` |
| Any other force | `NewMotion`, `Step` |

## Accuracy

| Result | Reference | Difference |
|---|---|---|
| Closest distance of Apophis, 13 April 2029 | JPL Horizons | 1 to 153 m, depending on the starting date |
| Greatest eclipse, 2 August 2027 | NASA | 0.6 s in time, 0.1 s of totality |

[MODEL.md](MODEL.md) has the forces, the method, the comparisons and the limits.

## Data

Positions, speeds and masses: NASA/JPL Horizons, 1 January 2021, ephemeris DE441. Orbit of Apophis: NASA/JPL Small-Body Database, solution 220.
[Data.txt](https://github.com/mirkobrombin/strata/blob/main/licenses/Data.txt) lists all sources.

## License

MIT OR Apache-2.0
