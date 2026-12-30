# Tidy Names

A small Blender add-on that renames all selected objects in one click.

| Before | After |
| --- | --- |
| `Cube` | `GEO_Cube_001` |
| `Cube.001` | `GEO_Cube_002` |
| `Light` | `LGT_Light_001` |

## Install

1. Download `tidy_names.py`.
2. In Blender, open **Edit > Preferences > Add-ons**.
3. Choose **Install from Disk** (called **Install** in older versions) and pick the file.
4. Enable **Tidy Names**.

The add-on is written for Blender 3.6 and later.

## Use

1. Select some objects in the 3D Viewport.
2. Press `N` to open the sidebar and choose the **Tidy Names** tab.
3. Click **Tidy Selected**. `Ctrl+Z` undoes it.

## Options

- **Base name**: use one name for everything. Leave it empty to keep the current names.
- **Type prefix**: adds `GEO_`, `LGT_`, `CAM_`, `EMP_`, `CRV_`, `RIG_` or `TXT_`. Other types get `OBJ_`.
- **Digits**: how many digits the number has.
- **Rename data too**: also renames the mesh, light or camera data. Data shared by several objects is skipped.

## Known limitations

- With an empty base name, a trailing number is replaced: `Wall_2` becomes `GEO_Wall_001`.
- Objects linked from another `.blend` file are skipped.

## Contributing

Bug reports and ideas are welcome in Issues.

## License

MIT, see [LICENSE](LICENSE).
