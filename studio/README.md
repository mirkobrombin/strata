# Strata Studio

Strata Studio is an editor for small 3D games and films that runs in a browser. You put shapes into a scene, give them
materials and light, tell them what they do in the game, and play it at once. The same window has a timeline: with cameras and
keys the scene becomes a film.

It is part of [Strata](../README.md), my toolkit for 3D games. Its browser renderer, `strata.web`, draws everything in the window,
the panels too. Their buttons, fields and sliders are components of Foundation UI that the studio draws in its own way. All of it is written in [Foundation](https://github.com/mirkobrombin/foundation-lang), a programming language I made.

To build it you need Linux with the Foundation SDK, Zig and Python. `tools/web`, a script in this repository, makes a folder with the
page in it:

```sh
tools/web studio build/studio
python3 -m http.server -d build/studio
```

Then open <http://localhost:8000>. The scene is kept in the browser. File saves it to a file, exports the game as one HTML
file that opens anywhere, and records the film as a video.

## Keys

| Key | What it does |
|---|---|
| Left button | Chooses a thing, or pulls a handle. Another press on a part of a film takes one piece of it, such as one tree. A shape can be pulled from the list into the scene. Pulled over the picture, it turns the view |
| Shift with the left button | Draws a box, and chooses what lies in it |
| Right button | Looks around. With W A S D it flies |
| Arrows | Fly without a button |
| Wheel, or two fingers | Closer and further |
| Q W E R | Choose, move, turn, change the size |
| F | Looks at what is chosen |
| G | Shows or hides the grid |
| P | Plays the game, Escape comes back |
| Space | Runs the film |
| Ctrl Z, Ctrl Y | Undo, redo |
| Ctrl D, Ctrl G | Copy, put in a group |
| Ctrl S, Ctrl O | Save, open |
| Tab, Shift Tab | Goes from part to part of the panels. Enter or Space presses the one with the line around it, and arrows move a slider or go up and down with a number |

## A film that is code

The studio can open a film that was written in Foundation instead of put together by hand. Its cameras lie on the timeline and its parts can be moved, turned, colored
and hidden, while the film goes on moving them by itself. [demos/holdon/edit](../demos/holdon/edit) and
[demos/blocks/edit](../demos/blocks/edit) do this with the two films of this repository:

```sh
tools/web demos/blocks/edit build/chase
```

To open a film of your own, copy one of the two folders. Its `host.c` is the C file between the page and the film: it defines `REEL`
before it includes `studio/host.c`, and gives four functions: `studio_reel_play` shows one
moment of the film, `studio_reel_shot` tells when each camera starts, `studio_reel_reach` how large each part is for a click, and
`studio_reel_letter` spells their names. A part of the film is what it draws while `Group` of the scene has the number of that part.

## A game that is code

A finished game can be opened too. Its doors, monsters and letters become things that you move, turn or hide, you can put
new shapes next to them, and Play starts the game with your changes. [Nightmare](https://lang.foundation/play/nightmare/editor/)
works like this. The file `host.c` of the game defines `REEL` and `GAME`, and gives two functions more than a film does:
`studio_reel_spot` tells where each part stands, with -1 for the player, and `studio_reel_put` takes the place that the
project gives it. In the page, `reel.play` receives 26 numbers for each thing and starts the game in a page of its own.

## The file

A scene is a text with one line for each thing. A line starts with a word, and numbers follow.

| Word | Numbers |
|---|---|
| `strata.scene/v1` | The first line |
| `name` | The name of the scene |
| `film` | How long the film is, in seconds |
| `sky` | Height, side and strength of the sun, fog, three for the color of the fog, exposure |
| `player` | 1 when seen from behind, speed, jump |
| `thing` | Number, number of its group, kind, shape, material, role, hidden, locked, folded, then place, turn, size and color with three each, rough, metal, varnish, glow, strength, reach, three for its way, pace, worth |
| `called` | The name of the thing above it |
| `key` | Number of the thing, track, time, three for the value, ease |

## Limits

- The studio needs a browser with WebGL 2. Programs for Windows and Linux do not come out of it yet.
- Shapes come from the list. It does not read 3D models from files.
- A video is recorded while the film runs, so a slow computer gives a film with fewer frames.
- The panels have no text for screen readers.
