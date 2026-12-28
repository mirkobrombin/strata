<div align="center">
  <img src="assets/brand/strata-icon.svg" width="128" alt="Strata logo">
  <h1>Strata</h1>
  <p><strong>A toolkit for making 3D games by writing code.</strong></p>
</div>

Strata draws the world, handles the physics and plays the sound, and you write the game on top. Your code is in
[Foundation](https://github.com/mirkobrombin/foundation-lang), a programming language I made. The games run on
Linux and Windows, and there is a version for the browser too.

On the desktop Strata is made for driving games for now: it comes with a car, computer drivers and a mountain
valley. The browser version is for games in first person and for films: [Nightmare](https://lang.foundation/play/nightmare/),
a short horror game, is made with it. [lang.foundation/strata](https://lang.foundation/strata/) shows more.

A game needs only code. If you prefer to put a scene together by hand, [Strata Studio](studio) is an editor that runs in a
browser, and the desktop version has one for driving games.

![Night Run, one of the demos](assets/media/night-run.jpg)

## Packages

| Package | Directory | Contains |
|---|---|---|
| `strata.game` | `game` | Game loop, world, cars, computer drivers, races, sound, chase camera and dashboard |
| `strata.play` | `play` | Projects: gameplay graphs, scenes, materials, camera moves, a menu, a map and the editor |
| `strata.render` | `render` | Terrain, cars, plants, lamps, sky and shadows, drawn small and made sharp over several frames |
| `strata.web` | `web` | The renderer in a browser with WebGL 2: rooms with computed light, sculpted shapes, stains, a torch, smoke and collisions |
| `strata.studio` | `studio` | An editor for games and films that runs in a browser, with its panels drawn by `strata.web` |
| `strata.screen` | `screen` | Text, shapes, wires and pictures over the image |
| `strata.graph` | `graph` | Typed gameplay graphs with a compiler and a debugger |
| `strata.runtime` | `runtime` | Vehicle and terrain simulation, collisions, physics, scenes and animation |
| `strata.gpu` | `gpu` | Vulkan 1.3, window, keyboard, controllers and sound output |
| `strata.math` | `math` | Vectors, angles, matrices and views |
| `strata.catalog` | `catalog` | Records of asset files, each named after its content |

## Use

Install the [Foundation SDK](https://lang.foundation/getting-started/) and add this line to the `foundation.package` of
your project:

```text
dependency strata.game ^0.5.1 registry foundation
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
        app.Show(world, chase.Follow(world, ride, app.Seconds))
    }
    app.Close()
    0
}
```

The renderer reads compiled shaders and materials from the folders `shaders` and `data`. Download both
into the folder you start the game from:

```sh
curl -L https://github.com/mirkobrombin/strata/releases/download/v0.5.1/strata-assets.tar.gz | tar -xz
```

`STRATA_SHADERS`, `STRATA_DATA` and `STRATA_FONTS` select other folders. Text uses Inter Medium and Inter
Bold from `/usr/share/fonts/inter`.

## Projects

A project is a folder with text files: a graph, a scene, materials, models and camera moves.
[projects/valley](projects/valley) is a time trial and [projects/night](projects/night) a race.

```sh
tools/game demos/player projects/valley
```

Tab opens the editor over the running game. It edits the graph, the scene, the materials and the camera
moves, and shows live values and breakpoints. Files that change on disk load while the game runs.
`build/player --export projects/valley build/valley` writes a folder with the game and everything it needs.

## Browsers

`strata.web` draws with the shaders of `strata.render`, translated to WebGL 2. Everything in a scene is made
in code: walls and furniture from boxes, bodies and objects from melted shapes, materials from a shader. The
light of standing lamps is computed once, when the scene is built. Shapes can have skin, cloth, fur or dented
metal as their surface, and the ground keeps footprints and stains.

```sh
tools/web demos/room build/room
python3 -m http.server -d build/room
```

[demos/room](demos/room) is a small room to walk through and shows all the parts a page needs.
[demos/blocks](demos/blocks) is the scene of the Strata page and a car chase of 30 seconds, and [demos/holdon](demos/holdon) is
a film of two and a half minutes without words. The build script and the shader translator are in this repository, not in the
registry package.

## Strata Studio

```sh
tools/web studio build/studio
python3 -m http.server -d build/studio
```

You put shapes, lamps and cameras into a scene, tell things what they do, and play the result in the same window. It saves a
game as one HTML file and a film as a video. It also opens films that are written in code: `tools/web demos/holdon/edit build/holdon-edit`
builds the editor with one inside. [studio](studio) has the keys and the file format.

## Demos

```sh
mkdir -p build
curl -L https://github.com/mirkobrombin/strata/releases/download/v0.5.1/strata-assets.tar.gz | tar -xz -C build
tools/game demos/nightrun
```

[demos](demos) lists all of them with their controls.

## Requirements

Foundation 1.7.2, x86_64 Linux or Windows, SDL2 and a GPU with Vulkan 1.3. Games are built on Linux, and
`tools/windows demos/player build/play.exe` builds one for Windows. The scripts in `tools` also use Zig as C
compiler and `glslangValidator`. Pages need only Foundation, Zig, Python and a browser with WebGL 2.
`strata.math`, `strata.catalog`, `strata.runtime` and `strata.graph` also pass the compiler checks for macOS.

## Current limits

- `strata.game` has one map, the alpine valley, with up to eight cars and 95 lamps in a frame.
- Lamps do not cast shadows, and solids collide only when the scene or `World.Fence` says so.
- An Intel Iris Xe laptop runs the projects at 57 to 60 frames per second in a 1920x1080 window. The scene
  itself is drawn at a lower resolution, which follows the load, and is then enlarged.
- Models come from OBJ files, without textures.
- A scene of `strata.web` has up to 24 materials, 64 standing lamps, 12 moving lights, 220 stains and one torch. Only the torch
  and the sun cast shadows that move.

## License

MIT OR Apache-2.0. The asset archive has its own sources and licenses, listed in
[licenses/Materials.txt](licenses/Materials.txt). The car model is CC BY 4.0.
