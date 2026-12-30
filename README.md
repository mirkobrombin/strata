<div align="center">
  <img src="assets/brand/strata-icon.svg" width="128" alt="Strata logo">
  <h1>Strata</h1>
  <p><strong>A toolkit for making 3D games by writing code.</strong></p>
</div>

Strata draws the world, handles the physics and plays the sound, and you write the game on top. Your code is in
[Foundation](https://github.com/mirkobrombin/foundation-lang), a programming language I made. The games run on
Linux and Windows, and there is a version for the browser too.

On the desktop Strata is made for driving games for now: it comes with a car, computer drivers and a mountain
valley. The browser version is for games with characters and for films: [Nightmare](https://lang.foundation/play/nightmare/),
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
| `strata.actors` | `actors` | Characters: walking, finding the way, guards that see and chase, shots, conversations and quest facts |
| `strata.studio` | `studio` | An editor for games and films that runs in a browser, with its panels drawn by `strata.web` |
| `strata.ui` | `ui` | Menus and panels for games: blocks, numbers, colors and lists, with keyboard, gamepad and touch |
| `strata.ui.web` | `ui/web` | Draws `strata.ui` in a browser, over a picture of `strata.web` |
| `strata.ui.screen` | `ui/screen` | Draws `strata.ui` in a window, on the canvas of `strata.screen` |
| `strata.ui.space` | `ui/space` | Places the components of a screen in a scene as solids, with their letters, for a game or a page in 3D |
| `strata.screen` | `screen` | Text, shapes, wires and pictures over the image |
| `strata.graph` | `graph` | Typed gameplay graphs with a compiler and a debugger |
| `strata.runtime` | `runtime` | Vehicle and terrain simulation, collisions, physics, scenes and animation |
| `strata.gpu` | `gpu` | Vulkan 1.3, window, keyboard, controllers and sound output |
| `strata.math` | `math` | Vectors, angles, matrices and views |
| `strata.science` | `science` | Calculations with 64-bit numbers: units, exact sums, tables, charts, NetCDF files and records that another computer can check |
| `strata.science.files` | `science/files` | Reading and writing whole files |
| `strata.orbit` | `orbit` | Paths of the planets, the Moon and small bodies, with relativity, and the shadow of the Moon on the Earth |
| `strata.catalog` | `catalog` | Records of asset files, each named after its content |

## Use

Install the [Foundation SDK](https://lang.foundation/getting-started/) and add this line to the `foundation.package` of
your project:

```text
dependency strata.game ^0.7.0 registry foundation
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
curl -L https://github.com/mirkobrombin/strata/releases/download/v0.7.0/strata-assets.tar.gz | tar -xz
```

`STRATA_SHADERS`, `STRATA_DATA` and `STRATA_FONTS` select other folders. Text uses Inter Medium and Inter
Bold from `/usr/share/fonts/inter`.

## Your own ground

Games made with `strata.game` start in a valley with a road and a river. To use another place, give the height of every
point:

```foundation
fn island(x f64, z f64) f64 { 14.0 - math.Root(x * x + z * z) / 30.0 }

var land = runtime.NewRelief(513, 3.0, 0.0, island)
land.Woods = 0.2
world.Found(land)
const car = world.AddCarAt(game.StrataGT(), game.Place { Position = math.Vector(0.0, 0.0, 0.0) })
```

This makes an island of 420 meters from the middle to the beach. The numbers are 513 heights along each side, 3 meters
between them and the level of the sea. `Woods` says how many trees grow. Heights can also come from a picture or from a
file, because the function is yours. Your own ground has no road, so cars go where the player steers or, with
`world.Seek`, to a point that you choose. [demos/island](demos/island) shows all of it.

## Characters

For a game with people instead of cars there is `strata.actors`. You describe a level as boxes and add a hero and
opponents. The package walks them around walls and up stairs, lets guards see, chase and strike, and tells your
game what happened. It also runs conversations and remembers facts, such as who has the key. It draws nothing, so
you can use it with `strata.web` or with a renderer of your own.

Here a guard finds somebody who comes out from behind a wall:

```foundation
package mygame

import strata.actors
import strata.math

fn at(x f64, z f64) math.Vec3 { math.Vec3 { X = x Y = 0.0 Z = z } }

fn main() i32 {
    var level = actors.NewLevel()
    discard level.Add(actors.Block { Center = at(0.0, -4.0) Half = math.Vec3 { X = 2.0 Y = 3.0 Z = 0.2 } })
    var crew = actors.NewCrew()
    const hero = crew.Learn(actors.Kind { Team = 1 Health = 25.0 })
    const guard = crew.Learn(actors.Kind { Team = 2 Harm = 10.0 })
    const me = crew.Add(hero, at(0.0, 0.0), actors.Mood.Led)
    discard crew.Add(guard, at(0.0, -8.0), actors.Mood.Stand)
    while crew.Alive(me) {
        // Walk out from behind the wall and stop there.
        crew.Lead(me, at(1.0 if crew.At(me).X < 6.0 else 0.0, 0.0), false)
        crew.Step(level, 1.0 / 60.0)
        for event in crew.Events {
            if event.What == actors.Happening.Saw { print("The guard saw you") }
            if event.What == actors.Happening.Hurt { print("The guard hit you") }
            if event.What == actors.Happening.Fell { print("You fell") }
        }
    }
    0
}
```

[demos/one](demos/one) is a whole game made with it, for the browser: a small cube crosses eight lands, talks to the
people of a village, beats guardians and learns to take their shapes. You can
[play it here](https://lang.foundation/play/one/).

To show your own character there, export it from Blender or another tool as a `.glb` file with bones and moves, and
convert it:

```sh
tools/person knight.glb page/people knight Idle Walk Run
```

This writes the shape, its pictures and the three moves. `person` and `load` in `strata.js` bring them into the page, and
these functions of `strata.web` move the character in every frame:

```foundation
web.Play(&motion, 1)
web.Advance(&motion, moves, seconds, 1.0, 0.25, true)
web.Hold(&scene.Actors[0], bones, motion.Now, place, yaw)
```

`Play` starts the second move, `Advance` goes on with it and takes a quarter of a second to get there from the move before,
and `Hold` puts the body into the scene. A character can have up to 32 bones. If yours has more, `tools/person` joins the
fingers and other small ones to the bone that holds them.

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

The build makes the interface library small and the rest fast. A file called `small` in the folder of a game
names its own packages that draw an interface, one on each line, as in [studio/small](studio/small).

[demos/room](demos/room) is a small room to walk through and shows all the parts a page needs.
[demos/blocks](demos/blocks) is the scene of the Strata page and a car chase of 30 seconds, and [demos/holdon](demos/holdon) has
the first four episodes of a film without words. The build script and the shader translator are in this repository, not in the
registry package.

### Phones

`tools/web` puts `touch.js` next to every page. It gives a game a stick for the left thumb and buttons for the right one, fills
the screen and keeps the picture on the long side, even when the phone is locked upright:

```js
import { gate, icons, touch } from './touch.js'

const pad = touch(view, {
  actions: [{ key: 0, name: 'Strike', icon: icons.strike }, { key: 1, name: 'Jump', icon: icons.jump }],
  press: key => game.press(key),
  look: (x, y) => { turn += x * 0.005; tilt += y * 0.004 },
})
await gate('My game')
```

In every frame `pad.stick` says where the thumb pushes, and `pad.set` hides a button or lights it. To make the controls look
like your game, give them a `skin`, and draw icons of your own with `squares` or `lines`:

```js
touch(view, { skin: { accent: '#3fb6a8', round: '26%', glass: '#102020cc', ink: '#dff' } })
```

For everything else write CSS for `.pad` in your page, which wins over the rules of `touch.js`. A button takes `at` and `wide`
to lie somewhere else. If you would rather make the controls yourself, call `wide()` alone: it does the screen and nothing more.

`sharp.js`, which `tools/web` copies too, finds how sharp the picture can be on each machine. It draws more points while the game
stays quick, and fewer when it gets slow. Give it the steps from light to sharp, the one to begin with, and what a step does:

```js
import { sharp } from './sharp.js'

const fine = sharp([0.5, 0.6, 0.8, 1], 1, share => game.fit(view.width, view.height, share))

function frame(now) {
  fine.tick(now - last)
}
```

## Science

`strata.science` is for calculations whose results other people check. A program gives units to its numbers, reads tables, draws charts and
writes a record with the SHA-256 of its inputs and results. The [guide](science/guide) has one page for each task.

[demos/tsunami](demos/tsunami) computes the tsunamis of 11 March 2011 and 27 February 2010 over the Pacific, on the desktop and in a browser,
and compares them with the buoys of NOAA. [demos/globe](demos/globe) draws a globe with numbers over it.

`strata.orbit` calculates the solar system from the positions of 1 January 2021. [demos/apophis](demos/apophis) is the pass of the asteroid Apophis on
13 April 2029, and [demos/eclipse](demos/eclipse) the total solar eclipse of 2 August 2027 with its times for any place. The model, its accuracy and its limits
are in [orbit/MODEL.md](orbit/MODEL.md).

`tools/results llvm c` repeats both calculations and compares every digit with the results in this repository.

A page around the game may need the machine too. The fourth value and the options of `sharp` say what to do then: `many` frames make
one measure, three frames longer than `fall` milliseconds halve the step at once, and `lost` is called when the lightest picture stays
below thirty frames a second.

```js
const fine = sharp(steps, 1, show, 0, { many: 20, fall: 100, lost: () => showPicture() })
```

The browser needs seconds to compile all the programs of the renderer. `prepare` from `strata.js` compiles the ones that you name one
after the other, while the page goes on. With `later` the others wait until the scene uses them:

```js
import { browser, prepare, cost } from './strata.js'

const made = await prepare(gl, shaders, [['screen', 'light'], ['scene+SOLIDS', 'scene+SOLIDS']])
const env = browser(gl, shaders, () => game.memory, [], [], { made, later: true })
```

A scene with `Clear` that has no torch either can take `plain(shaders)` in place of `shaders`: the programs for the sky and the torch are
left out, so the others compile sooner. `Dull` leaves out the pass for metal and clear layers.

`cost(gl, draw)` draws and gives the milliseconds until the graphics card had the picture ready. `demos/carousel` uses all of these.
Its page shows a still picture first, puts the cards that move in its place when the machine is quick enough, and draws only while
something changes.

A scene with many small solids sends them to the graphics card in fewer steps when the host gives `Batch` more room, with 36 numbers for
each solid, and sets `BatchRoom` to how many fit.

## Menus and panels

`strata.ui` has the components for the menus of a game and the panels of an editor. It is made of Foundation UI, which is part
of the Foundation SDK, so a menu is a value of your own and a function that draws it:

```foundation
import foundation.ui
import strata.ui as kit

struct Settings {
    Volume f64 = 0.8
    Quality usize = 1
    QualityOpen bool = false
    Playing bool = false
}

fn draw(&state Settings, &screen ui.Screen) void {
    screen.Look = kit.Looks().For(screen.Dark)
    kit.Panel(&screen, "Settings")
    const volume = kit.Amount { Label = "Volume" }
    discard volume.Draw(&screen, &state.Volume)
    const quality = kit.Chooser { Label = "Quality" }
    discard quality.Draw(&screen, ["Low", "Medium", "High"], &state.Quality, &state.QualityOpen)
    if kit.MainButton(&screen, "Play") { state.Playing = true }
    screen.End()
}
```

`Amount` is a number with a field and a slider, `Chooser` a list that opens, `Block` a button and `Slab` a panel. All the
components of Foundation UI work beside them, such as `screen.Switch`, `screen.Field` and `ui.ColorField`.

The game keeps a session, arranges it for the size of the menu and draws the frame over its picture. In a window:

```foundation
import strata.ui.screen as canvas

var menu = ui.NewSession<Settings>(Settings {}, true, draw)
const frame = canvas.Arrange<Settings>(menu, app.Canvas, 420, 640)
canvas.Draw(&app.Canvas, frame, 40.0, 40.0)
```

In a browser, `strata.ui.web` has the same two functions for the `Paper` of `strata.web`. The session gets what the player does
through `PointerDown`, `KeyDown` and the other functions of Foundation UI, and `kit.Walk` moves through the menu with the arrows
or a gamepad.

A game makes its own style from this one. `kit.Looks()` gives the colors, which it can change, and a component of its own can
keep a `Block` and change its paint. `demos/menu` has a menu with three styles, one of them its own:

```sh
tools/web demos/menu build/menu
python3 -m http.server -d build/menu
```

A game can also draw its menu by itself, on a sign that leans with the scene or with pictures. `screen.Own` gives the next
component a place, and `screen.Touched` says whether the pointer or the keyboard is on it, so the game draws only how it looks. The
menu of `strata.play` and the panels of the studio work like this.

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
curl -L https://github.com/mirkobrombin/strata/releases/download/v0.7.0/strata-assets.tar.gz | tar -xz -C build
tools/game demos/nightrun
```

[demos](demos) lists all of them with their controls.

## Requirements

Foundation 1.7.10 or newer, x86_64 Linux or Windows, SDL2 and a GPU with Vulkan 1.3. Games are built on Linux, and
`tools/windows demos/player build/play.exe` builds one for Windows. The scripts in `tools` also use Zig as C
compiler and `glslangValidator`. Pages need only Foundation, Zig, Python and a browser with WebGL 2.
`strata.math`, `strata.catalog`, `strata.runtime` and `strata.graph` also pass the compiler checks for macOS. `strata.science`,
`strata.science.files` and `strata.orbit` need no graphics card.

Foundation 1.7.4 or newer, x86_64 Linux or Windows, SDL2 and a GPU with Vulkan 1.3. `strata.ui`, `strata.play` and the studio need
Foundation 1.8. Games are built on Linux, and `tools/windows demos/player build/play.exe` builds one for Windows. The scripts in
`tools` also use Zig as C compiler and `glslangValidator`. Pages need only Foundation, Zig, Python and a browser with WebGL 2.
`strata.math`, `strata.catalog`, `strata.runtime` and `strata.graph` also pass the compiler checks for macOS.

## Current limits

- The canvas of `strata.screen` has the letters of Latin scripts only, and screen readers do not
  read a menu that a game draws.
- `strata.game` has one map, the alpine valley, with up to eight cars and 95 lamps in a frame.
- Lamps do not cast shadows, and solids collide only when the scene or `World.Fence` says so.
- An Intel Iris Xe laptop runs the projects at 57 to 60 frames per second in a 1920x1080 window. The scene
  itself is drawn at a lower resolution, which follows the load, and is then enlarged.
- Models come from OBJ files, without textures.
- A scene of `strata.web` has up to 24 materials, 64 standing lamps, 12 moving lights, 220 stains and one torch. Only the torch
  and the sun cast shadows that move.

## License

MIT OR Apache-2.0. The asset archive has its own sources and licenses, listed in
[licenses/Materials.txt](licenses/Materials.txt). The car model is CC BY 4.0. The sources of the scientific data are in
[licenses/Data.txt](licenses/Data.txt).
