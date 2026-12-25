import numpy as np
from PIL import Image

from colors import red, blue, green, black
from operations import (
    dots,
    formatImageToRGBA,
    horizontal_lines_non_transparent,
    lines_horizontal,
    lines_vertical,
    overlay_image,
    replaceBlackWithTransparency,
    replaceWhiteWithTransparency,
    toBinaryImage,
    vertical_lines_non_transparent,
)


def solid(color, size=(8, 8), mode="RGB"):
    return Image.new(mode, size, color)


def test_lines_horizontal_paints_every_other_row():
    img = lines_horizontal(solid(black, (4, 4)), red, line_thickness=1)
    assert img.getpixel((0, 0)) == red
    assert img.getpixel((3, 1)) == black
    assert img.getpixel((3, 2)) == red


def test_lines_vertical_paints_every_other_column():
    img = lines_vertical(solid(black, (4, 4)), blue, line_thickness=1)
    assert img.getpixel((0, 3)) == blue
    assert img.getpixel((1, 0)) == black
    assert img.getpixel((2, 0)) == blue


def test_dots_paints_grid_points_only():
    img = dots(solid(black, (6, 6)), green, dot_spacing=3)
    assert img.getpixel((0, 0)) == green
    assert img.getpixel((3, 3)) == green
    assert img.getpixel((1, 1)) == black


def test_to_binary_image_thresholds_to_black_and_white():
    img = toBinaryImage(solid((200, 200, 200)), threshold=128)
    assert img.mode == "L"
    assert img.getpixel((0, 0)) == 255
    dark = toBinaryImage(solid((10, 10, 10)), threshold=128)
    assert dark.getpixel((0, 0)) == 0


def test_replace_white_with_transparency_clears_only_white():
    img = Image.new("RGBA", (2, 1))
    img.putpixel((0, 0), (255, 255, 255, 255))
    img.putpixel((1, 0), (0, 0, 0, 255))
    out = np.array(replaceWhiteWithTransparency(img))
    assert out[0, 0, 3] == 0
    assert out[0, 1, 3] == 255


def test_replace_black_with_transparency_clears_only_black():
    img = Image.new("RGBA", (2, 1))
    img.putpixel((0, 0), (0, 0, 0, 255))
    img.putpixel((1, 0), (255, 255, 255, 255))
    out = np.array(replaceBlackWithTransparency(img))
    assert out[0, 0, 3] == 0
    assert out[0, 1, 3] == 255


def test_format_image_to_rgba_converts_mode():
    assert formatImageToRGBA(Image.new("L", (2, 2), 255)).mode == "RGBA"
    already = Image.new("RGBA", (2, 2))
    assert formatImageToRGBA(already) is already


def test_vertical_lines_non_transparent_only_draws_opaque_pixels():
    src = Image.new("RGBA", (4, 2), (0, 0, 0, 0))
    src.putpixel((0, 0), (0, 0, 0, 255))  # only opaque pixel
    out = np.array(vertical_lines_non_transparent(src, red, line_spacing=2))
    assert tuple(out[0, 0]) == (*red, 255)
    assert out[1, 0, 3] == 0  # transparent source pixel stays empty
    assert out[0, 1, 3] == 0  # column 1 is not on a line


def test_horizontal_lines_non_transparent_draws_on_rows():
    src = Image.new("RGBA", (2, 4), (0, 0, 0, 255))
    out = np.array(horizontal_lines_non_transparent(src, blue, line_spacing=2))
    assert tuple(out[0, 0]) == (*blue, 255)
    assert out[1, 0, 3] == 0


def test_overlay_image_pastes_using_alpha():
    base = solid(black, (4, 4), mode="RGBA")
    top = Image.new("RGBA", (2, 2), (255, 0, 0, 255))
    overlay_image(base, top, position=(1, 1))
    assert base.getpixel((1, 1)) == (255, 0, 0, 255)
    assert base.getpixel((0, 0)) == (0, 0, 0, 255)


def test_max_line_thickness_is_half_the_spacing_and_never_below_one():
    from operations import max_line_thickness
    assert max_line_thickness(2) == 1
    assert max_line_thickness(3) == 1
    assert max_line_thickness(4) == 2
    assert max_line_thickness(9) == 4
    assert max_line_thickness(1) == 1
