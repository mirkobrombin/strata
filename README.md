<div align="center">
  <img src="assets/brand/strata-icon.svg" width="128" alt="Strata logo">
  <h1>Strata</h1>
  <p><strong>A game SDK written in Foundation.</strong></p>
</div>

Strata is a set of [Foundation](https://github.com/mirkobrombin/foundation-lang) packages for making 3D
games in code. It opens a window, simulates cars and terrain, draws them with Vulkan and plays the sound.
No editor and no project file are needed. Gameplay graphs are optional.

![Night Run, one of the demos](assets/media/night-run.jpg)

## Packages

| Package | Directory | Contains |
|---|---|---|
| `strata.game` | `game` | Game loop, world, cars, computer drivers, races, sound, chase camera and dashboard |
| `strata.render` | `render` | Terrain, cars, plants, lamps, sky, shadows and temporal reconstruction |
| `strata.screen` | `screen` | Text, shapes, wires and pictures over the image |
| `strata.graph` | `graph` | Typed gameplay graphs with a compiler and a debugger |
| `strata.runtime` | `runtime` | Vehicle and terrain simulation, collisions, physics, scenes and animation |
| `strata.gpu` | `gpu` | Vulkan 1.3, window, keyboard, controllers and sound output |
| `strata.math` | `math` | Vectors and angles |
| `strata.catalog` | `catalog` | Content addressed asset records |

## Use

```text
dependency strata.game ^0.1.0 registry foundation
```

This is a complete game, a car on a mountain road:

```foundation
package mygame

import strata.game

fn main() i32 {
    const opened = game.Open("My game") else reason {
        print(reason)
        return 1
    }
    var app = opened
    var world = game.NewWorld()
    const car = world.AddCar(game.StrataGT(), -300.0, 1.9)
    var chase = game.Chase {}
    while app.Next() {
        world.Drive(car, app.Wheel())
        world.Step(app.Steps)
        const ride = world.Ride(car)
        app.Sounds.Listen(world, car)
        game.Gauge(&app, ride)
        app.Show(world, chase.Follow(ride, app.Seconds))
    }
    app.Close()
    0
}
```

The renderer reads compiled shaders and materials from the folders `shaders` and `data`. Download both
into the folder you start the game from:

```sh
curl -L https://github.com/mirkobrombin/strata/releases/download/v0.1.0/strata-assets.tar.gz | tar -xz
```

`STRATA_SHADERS`, `STRATA_DATA` and `STRATA_FONTS` select other folders. Text uses Inter Medium and Inter
Bold from `/usr/share/fonts/inter`.

## Demos

```sh
mkdir -p build
curl -L https://github.com/mirkobrombin/strata/releases/download/v0.1.0/strata-assets.tar.gz | tar -xz -C build
tools/game demos/nightrun
```

[demos](demos) lists all of them with their controls.

## Requirements

Foundation 1.6.0, x86_64 Linux, SDL2 and a GPU with Vulkan 1.3. The scripts in `tools` also use Zig as C
compiler and `glslangValidator`. `strata.math`, `strata.catalog`, `strata.runtime` and `strata.graph` contain
no Linux code and pass the compiler checks for macOS and Windows.

## Current limits

- `strata.game` has one map, the alpine valley, with up to eight cars and 95 lamps in a frame.
- Lamps do not cast shadows, and solids attached to an entity do not collide.
- Night Run takes about 33 ms for a frame on an Intel Iris Xe laptop.

## License

MIT OR Apache-2.0. The asset archive has its own sources and licenses, listed in
[licenses/Materials.txt](licenses/Materials.txt). The car model is CC BY 4.0.
