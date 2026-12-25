import dataclasses

import pytest

from colors import CLASSIC, PALETTES, Palette

ROLES = [f.name for f in dataclasses.fields(Palette) if f.name != "name"]


def test_palette_names_match_their_keys():
    for key, palette in PALETTES.items():
        assert palette.name == key


def test_every_palette_defines_each_role_as_an_rgb_triple():
    for palette in PALETTES.values():
        for role in ROLES:
            color = getattr(palette, role)
            assert len(color) == 3, (palette.name, role)
            assert all(isinstance(c, int) and 0 <= c <= 255 for c in color), (palette.name, role)


def test_default_palette_is_registered():
    assert PALETTES["Classic"] is CLASSIC


def test_palettes_are_immutable():
    with pytest.raises(dataclasses.FrozenInstanceError):
        CLASSIC.red = (0, 0, 0)
