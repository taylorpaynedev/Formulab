from PIL import Image

from formulas import dual_vertical_frame, f2_frame, four_way_frame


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
