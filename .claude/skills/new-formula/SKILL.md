---
name: new-formula
description: Use when adding or changing a pixel-sorting formula in this project. Enforces the layering: operations.py for pixel and mask helpers, geometry.py for transforms, loaders.py for file I/O, formulas.py for the per-frame formula composed from those, formula_catalog.py to register it, and tests for each piece.
---

# Adding a formula

This project has four layers. A formula is only a composition of the layers below it. Do not reach past them.

| Layer | File | Holds | Rule |
|---|---|---|---|
| Operations | `operations.py` | Pixel and mask helpers: thresholding, transparency, line masks, overlay, dots | Pure PIL/NumPy. No file paths, no palettes, no formula names. |
| Geometry | `geometry.py` | Transforms: rotate, flip, resize, dimensions | Pure. Takes an image and returns an image. |
| Loaders | `loaders.py` | Reading and writing files | The only place that opens or saves files. |
| Formulas | `formulas.py` | `*_frame(...)` functions that take PIL frames and return one RGBA frame | Composes the layers above. Takes `palette` and any numeric options as parameters with defaults. |
| Catalog | `formula_catalog.py` | `FORMULAS` entry: `name -> (input count, lambda(frames, palette, line_spacing))` | Adapts the frame function to the GUI's calling convention. |

## Steps

1. **Find what already exists.** Grep `operations.py` and `geometry.py` before writing any pixel code. If a helper exists, use it. If the new logic is a reusable pixel or mask operation, add it to `operations.py` with its own test. If it is a transform, add it to `geometry.py`.
2. **Write the frame function in `formulas.py`.**
   - Signature: `def <name>_frame(frame1, ..., threshold, palette=CLASSIC, <options>=<default>)`.
   - Take colors only from `palette.<role>`. Keep `white` and `black` as fixed constants.
   - Do not open files, call `Image.open`, or read from disk in a formula.
   - Return one `RGBA` image the same size as the input.
3. **Register it in `formula_catalog.py`.** Add an entry to `FORMULAS` with the number of inputs and a lambda `(frames, palette, line_spacing)`. Ignore arguments the formula does not use. Do not add GUI code; the window reads the catalog.
4. **Test each layer.**
   - New helper in `operations.py` or `geometry.py`: a test in `tests/test_operations.py` or `tests/test_geometry_and_loaders.py`.
   - New frame function: a test in `tests/test_formulas.py` checking mode and size, plus one checking that the palette changes the output.
   - New catalog entry: add it to the parametrized checks in `tests/test_formula_catalog.py`, which already run every formula.
5. **Run `pytest`.** The 60% coverage gate in `pytest.ini` must still pass.

## Checks before you report done

- [ ] No `Image.open`, file path, or GUI import inside `formulas.py` or `formula_catalog.py`.
- [ ] No hard-coded color tuples in `formulas.py`. Every color comes from `palette`.
- [ ] No duplicated pixel logic that already exists in `operations.py`.
- [ ] The formula appears in `FORMULAS`, so the GUI picks it up without edits to `gui.py`.
- [ ] New logic has a test; `pytest` passes.

## Known exceptions

- `f1` in `formulas.py` opens an image itself. It is an older file-based script, not a pattern to copy.
- `dualVerticalSplicer`, `fourWaySplicer`, and `f2` are file-based wrappers around the `*_frame` functions. Add new formulas as `*_frame` functions, not as file wrappers, unless the user asks for a file-based script.
