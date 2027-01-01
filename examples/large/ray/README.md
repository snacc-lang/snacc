# ray

A ray tracer: balls, triangle meshes and a floor with shadows and mirrors, written into a PNG. It traces eight rays at a time with [lanes](../../../docs/language/lanes.md), on all cores, and is the same source for a machine and for WebAssembly.

![Three large balls in front of small ones on a floor of squares, under a golden ring](picture.png)

```sh
snacc run examples/large/ray                   # writes out.png
snacc run examples/large/ray --scene examples/large/ray/scene.toml
```

And as a [module](../../../docs/tools/wasm.md), which sees the files of the directory that it is given:

```sh
snacc build examples/large/ray --target wasm32-wasi --out ray.wasm
wasmtime run --dir . ray.wasm --out out.png
```

`--help` lists the options. `--how one` keeps to one thread, and `--how tasks` shares the work out with `std.tasks` and says how far it is, where `std.parallel` is the default. All three give the same bytes, and so do both targets. A module has one thread.

The picture above is what the program writes, and a test fails when it no longer does. To make it anew:

```sh
snacc run examples/large/ray --width 400 --height 225 --out examples/large/ray/picture.png
```

## Scenes

`scene.toml` names a camera, the direction of the light, the colour of the sky, materials, balls, and meshes as Wavefront OBJ files beside it. Of those only the `v` and `f` lines are read.

## How it is built

| Read | For |
|---|---|
| `main.sn` | the options, and from them to the file |
| `math/` | `vec.sn` for one point or direction, `wide.sn` for eight at once |
| `scene/` | what there is to see, in `scene.sn`: the one in `built.sn`, or one that `load.sn` reads. `shape.sn` and `obj.sn` make triangles, and `tree.sn` puts them into boxes in boxes |
| `render/` | from the scene to pixels: `view.sn` aims the rays of `rays.sn`, `nearest.sn` asks `sphere.sn` and `mesh.sn` what they meet, `surface.sn` says what is there, `light.sn` follows the light, and `picture.sn` shares out the rows |
| `image/` | `png.sn` |

A ray does not ask every triangle whether it meets it. It asks the box around all of them, then the two boxes inside, and goes on only into those that it passes through.
