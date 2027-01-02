# Demos

| Demo | Start | About |
|---|---|---|
| Night Run | `tools/game demos/nightrun` | A night race against four cars, made with `strata.game` |
| Island | `tools/game demos/island` | A drive around an island in the sea. The ground is made by the demo itself, with `strata.game` |
| Player | `tools/game demos/player projects/valley` | Opens a project with its graph and the editor, made with `strata.play` |
| Valley | `tools/valley` | Free drive through the valley, made with `strata.render` |
| Room | `tools/web demos/room build/room` | A lit room in a browser, made with `strata.web` |
| Blocks | `tools/web demos/blocks build/blocks` | Blocks that build figures and a car chase, the scene of the [Strata page](https://lang.foundation/strata/) |
| One | `tools/web demos/one build/one` | An adventure through eight lands made of cubes, on a computer or a phone, made with `strata.actors` and `strata.web` |
| Tsunami | See [tsunami](tsunami) | The tsunamis of 11 March 2011 (Japan) and 27 February 2010 (Chile) over the Pacific, computed on the desktop or in a browser and compared with the buoys of NOAA, made with `strata.science` and `strata.web` |
| Menu | `tools/web demos/menu build/menu` | A menu over a tower that turns, with three styles, made with `strata.ui` and `strata.web`. Needs Foundation 1.8 |
| Carousel | `tools/web demos/carousel build/carousel` | Seven cards of components drawn as solids, with six effects, made with `strata.ui.space` and `strata.web`. Needs Foundation 1.8 |
| Keys | `tools/web demos/keys build/keys` | A stage piano with eight sounds, drums and a looper that keeps notes, made with `strata.ui` and `strata.web`. Needs Foundation 1.8 |
| Panel | `tools/panel` | Draws a panel of `strata.ui` with Vulkan, without a window, and writes `dark.png` and `light.png` in `build`. Needs FFmpeg, Inter and Foundation 1.8 |
| Hold On | `tools/web demos/holdon build/holdon` | A film without words, drawn while you watch, made with `strata.web` |
| Apophis | `tools/web demos/apophis build/apophis` | The flight of the asteroid from 2021 to its pass of 13 April 2029, calculated in the browser with `strata.orbit` |
| Eclipse | `tools/web demos/eclipse build/eclipse` | The total solar eclipse of 2 August 2027: the band, the shadow and the times for any place, with `strata.orbit` |
| Globe | `tools/web demos/globe build/globe` | A globe with sharp coasts, example heights and example numbers in colours, made with `strata.web` |
| Strata Studio with a film | `tools/web demos/holdon/edit build/holdon-edit`, or `demos/blocks/edit` | The editor with Hold On or the car chase opened in it |
| Strata GT film | `tools/launch` | A 34 second film rendered offline. Needs FFmpeg and Inter |
| Valley road, Relay, Vault, Pulse | `tools/probe --play`, `--relay`, `--vault` | Four games on a compute shader renderer with a C layer for Vulkan and SDL |

Apophis and Eclipse open a saved result. After a change of the calculation make it again with `tools/calculate build/eclipse demos/eclipse/page`.

Night Run, Island, Player and Valley need the asset archive, see the [README](../README.md#demos). The other scripts need
`TMPDIR` set to a private folder. `tools/package-linux all` builds the four games as archives.

## Controls

W A S D or the arrows drive or walk, and Escape quits, except in Player. A controller works in every game.

| Game | Keys |
|---|---|
| Player | Space handbrake, H automatic driver, R restart, Tab editor, Escape menu, F11 full screen |
| Night Run | Space handbrake, H automatic driver, R restart |
| Island | Space handbrake, H automatic driver, R restart |
| Valley | Space brake, H automatic driver, R restart |
| Room | A drag looks around |
| Apophis, Eclipse | A drag or the arrows turn, the wheel, two fingers or + and - zoom, 0 resets the view |
| One | The mouse looks, a click strikes, Space jumps, E talks, R opens the vortex, 1 to 4 change the form |
| Menu | Tab or a gamepad goes through the menu, Enter presses, Escape opens it again. A number can be pulled to the side |
| Carousel | A click presses a control, a drag turns the ring, Tab goes through the controls of the front card, the arrows change card or value |
| Keys | The mouse, fingers, MIDI or two rows of letters play. Enter records, closes the loop and records on top, Space holds the notes, the arrows up and down change the octave, Tab goes through the panel |
| Valley road | Space follows the road, T time trial, E endurance, C last gate, L load, R free drive |
| Relay | W, Up or Space jump, R restart |
| Vault | Space stuns the sentry, L last checkpoint, R restart |
| Pulse | Three goals win. `./pulse` in the archive starts a match against the computer |

Set `STRATA_INPUT` to a file such as `templates/input/ijkl.input` to change the keys of the last four.
