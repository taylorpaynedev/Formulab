from PIL import Image

from geometry import flip_horizontal, flip_vertical, resize_image, rotate_image, get_image_dimensions
from loaders import load_image, save_image


def test_rotate_90_swaps_dimensions():
    img = Image.new("RGB", (10, 4))
    assert rotate_image(img, 90).size == (4, 10)


def test_flip_horizontal_and_vertical():
    img = Image.new("RGB", (2, 2), (0, 0, 0))
    img.putpixel((0, 0), (255, 0, 0))
    assert flip_horizontal(img).getpixel((1, 0)) == (255, 0, 0)
    assert flip_vertical(img).getpixel((0, 1)) == (255, 0, 0)


def test_resize_and_dimensions():
    img = resize_image(Image.new("RGB", (10, 10)), (5, 3))
    assert get_image_dimensions(img) == (5, 3)


def test_save_then_load_round_trip(tmp_path):
    path = tmp_path / "out.png"
    save_image(Image.new("RGB", (3, 3), (1, 2, 3)), path)
    loaded = load_image(path)
    assert loaded.size == (3, 3)
    assert loaded.getpixel((0, 0)) == (1, 2, 3)
