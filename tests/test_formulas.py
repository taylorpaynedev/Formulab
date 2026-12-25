import numpy as np
import pytest
from PIL import Image

from formulas import dual_horizontal_frame, dual_vertical_frame, f2_frame, four_way_frame
import formulas


def test_f2_frame_returns_rgba_image_same_size_as_input():
    frame1 = Image.new("RGB", (20, 20), (255, 255, 255))
    frame2 = Image.new("RGB", (20, 20), (0, 0, 0))
    out = f2_frame(frame1, frame2, threshold=128)
    assert out.mode == "RGBA"
    assert out.size == (20, 20)


def test_dual_vertical_frame_returns_rgba_image_same_size_as_input():
    frame1 = Image.new("RGB", (20, 20), (255, 255, 255))
    frame2 = Image.new("RGB", (20, 20), (0, 0, 0))
    out = dual_vertical_frame(frame1, frame2, threshold=128)
    assert out.mode == "RGBA"
    assert out.size == (20, 20)


def test_four_way_frame_returns_rgba_image_same_size_as_input():
    frames = [Image.new("RGB", (20, 20), c) for c in [(255, 255, 255), (0, 0, 0), (255, 255, 255), (0, 0, 0)]]
    out = four_way_frame(*frames, threshold=128)
    assert out.mode == "RGBA"
    assert out.size == (20, 20)


def test_dual_horizontal_frame_returns_rgba_image_same_size_as_input():
    from formulas import dual_horizontal_frame
    frame1 = Image.new("RGB", (20, 20), (255, 255, 255))
    frame2 = Image.new("RGB", (20, 20), (0, 0, 0))
    out = dual_horizontal_frame(frame1, frame2, threshold=128)
    assert out.mode == "RGBA"
    assert out.size == (20, 20)


def _random_frame(seed):
    rng = np.random.default_rng(seed)
    return Image.fromarray(rng.integers(0, 256, (20, 20, 3), dtype=np.uint8), "RGB")


def _record_line_layers(monkeypatch, helper_name, run):
    """Run a splicer frame and return each line layer it builds, before they are merged."""
    layers = []
    real = getattr(formulas, helper_name)

    def spy(image, color, *args, **kwargs):
        out = real(image, color, *args, **kwargs)
        layers.append((kwargs.get("position", (0, 0)), np.array(out)[..., 3] > 0))
        return out

    monkeypatch.setattr(formulas, helper_name, spy)
    run()
    return layers


def _pixels_by_image(layers, image1_offset):
    """Union of drawn pixels per image. Image 2 is drawn at offset (0, 0); image 1 at image1_offset."""
    grouped = {}
    for pos, mask in layers:
        grouped.setdefault(pos, []).append(mask)
    assert set(grouped) == {(0, 0), image1_offset}, f"images must draw on separate grids, got offsets {sorted(grouped)}"
    return np.logical_or.reduce(grouped[image1_offset]), np.logical_or.reduce(grouped[(0, 0)])


# (spacing, requested thickness, thickness actually drawn). Requests above spacing // 2 get capped.
SPLICE_SETTINGS = [
    (2, 1, 1), (3, 1, 1), (4, 1, 1),
    (2, 2, 1), (3, 2, 1),  # capped to 1: two thickness-2 sets need spacing 4
    (4, 2, 2), (5, 9, 2), (6, 3, 3),
]


@pytest.mark.parametrize("spacing,requested,drawn", SPLICE_SETTINGS)
def test_dual_vertical_frame_image_1_and_image_2_never_share_pixels(monkeypatch, spacing, requested, drawn):
    frame1, frame2 = _random_frame(1), _random_frame(2)
    layers = _record_line_layers(monkeypatch, "vertical_lines_non_transparent",
                                 lambda: dual_vertical_frame(frame1, frame2, threshold=128,
                                                             line_spacing=spacing, line_thickness=requested))
    image1, image2 = _pixels_by_image(layers, image1_offset=(drawn, 0))
    assert image1.any() and image2.any()
    assert not (image1 & image2).any()
    if drawn == 1 and spacing % 2 == 0:
        # One-pixel lines with even spacing alternate columns: image 2 even, image 1 odd.
        assert not image1[:, 0::2].any()
        assert not image2[:, 1::2].any()


@pytest.mark.parametrize("spacing,requested,drawn", SPLICE_SETTINGS)
def test_dual_horizontal_frame_image_1_and_image_2_never_share_pixels(monkeypatch, spacing, requested, drawn):
    frame1, frame2 = _random_frame(3), _random_frame(4)
    layers = _record_line_layers(monkeypatch, "horizontal_lines_non_transparent",
                                 lambda: dual_horizontal_frame(frame1, frame2, threshold=128,
                                                               line_spacing=spacing, line_thickness=requested))
    image1, image2 = _pixels_by_image(layers, image1_offset=(0, drawn))
    assert image1.any() and image2.any()
    assert not (image1 & image2).any()
    if drawn == 1 and spacing % 2 == 0:
        # One-pixel lines with even spacing alternate rows: image 2 even, image 1 odd.
        assert not image1[0::2, :].any()
        assert not image2[1::2, :].any()
