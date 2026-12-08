# The Coffee Collection

Nine coffees modeled in Blender 5.3 with real espresso, steamed milk and foam layers: Espresso, Macchiato, Cappuccino, Flat White, Americano, Latte, Mocha, Iced Latte and a Moka Pot.

**Website:** https://jaigod.github.io/coffee-collection/

![3D lineup](renders/3d_lineup.jpg)

## Play the game: Dial In

**[Play Dial In in your browser](https://jaigod.github.io/dial-in/)** · [source](https://github.com/JaiGod/dial-in)

A bean-to-cup coffee game made in Godot 4 to go with this collection. Sort green beans, roast them along a target curve, dial in an espresso and pour latte art, then get a cupping score.

[![Dial In title screen](renders/game_dial_in.png)](https://jaigod.github.io/dial-in/)

## What is in here

| Folder | Contents |
| --- | --- |
| `index.html` | Coffee-lounge website: menu cards, interactive 3D viewer, 2D guide, 3D renders, background music |
| `renders/` | 2D infographic render (`2d_coffee_guide`) and 3D cinematic renders (`3d_lineup`, `3d_hero`, `3d_flatlay`) |
| `models/` | One `.glb` per coffee plus the full scene, exported from Blender |
| `blender/` | `coffee_collection.blend` and the Python scripts that build, render and export the scene |
| `audio/` | Background music (see credits) |

The `.blend` holds two scenes: **Cinematic3D** (wood table, beans, steam, warm lights, three cameras) and **Infographic2D** (orthographic camera, glass cups, layer labels).

![2D guide](renders/2d_coffee_guide.jpg)

## Modeling notes

Everything is built at real size (1 Blender unit = 10 cm): the espresso demitasse is 6.5 cm across, the cappuccino cup 9.5 cm, the latte glass 13 cm tall and the 3-cup moka pot 16 cm tall. Hot drinks get ear handles joined to the wall at two points, the iced latte is a plain tumbler, saucers have a well for the cup foot, and the moka pot has its eight-sided body, top-mounted grip, lid hinge and brass safety valve.

## Credits

3D models, renders and website by Jaineil Rana.

Music:

- "Lobby Time" Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0. https://creativecommons.org/licenses/by/4.0/
- "Bossa Antigua" Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0. https://creativecommons.org/licenses/by/4.0/
