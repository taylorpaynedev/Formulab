from PIL import Image

from formulas import f2_frame
from formula_catalog import (
    FORMULAS,
    THRESHOLD,
    chosen_sources,
    combine,
    frames_at,
    input_count,
    is_still,
    result_frames,
)


def solid(color, size=(20, 20)):
    return Image.new("RGB", size, color)


def test_input_counts_match_formulas():
    assert input_count("Dual vertical splicer") == 2
    assert input_count("GIF overlay (f2)") == 2
    assert input_count("Four-way splicer") == 4


def test_chosen_sources_is_none_until_every_needed_slot_is_set():
    assert chosen_sources({1: [solid((0, 0, 0))], 2: None}, "Dual vertical splicer") is None


def test_chosen_sources_returns_needed_slots_in_order_and_ignores_extra():
    a, b, c = [solid((0, 0, 0))], [solid((255, 255, 255))], [solid((1, 1, 1))]
    got = chosen_sources({1: a, 2: b, 3: c, 4: None}, "Dual vertical splicer")
    assert got == [a, b]
    assert chosen_sources({1: a, 2: b, 3: c, 4: [solid((2, 2, 2))]}, "Four-way splicer")[2] is c


def test_frames_at_loops_shorter_sources():
    long = [solid((1, 0, 0)), solid((2, 0, 0)), solid((3, 0, 0))]
    short = [solid((0, 1, 0)), solid((0, 2, 0))]
    frames = frames_at([long, short], 2)
    assert frames[0] is long[2]
    assert frames[1] is short[0]


def test_is_still_only_when_every_source_is_one_image():
    assert is_still([[solid((0, 0, 0))], [solid((0, 0, 0))]])
    assert not is_still([[solid((0, 0, 0))], [solid((0, 0, 0)), solid((0, 0, 0))]])


def test_result_frames_length_follows_first_source():
    first = [solid((0, 0, 0)), solid((255, 255, 255)), solid((0, 0, 0))]
    second = [solid((255, 255, 255))]
    out = result_frames([first, second], "Dual vertical splicer")
    assert len(out) == 3
    assert all(f.mode == "RGBA" and f.size == (20, 20) for f in out)


def test_each_formula_produces_rgba_of_input_size():
    for name, (count, _) in FORMULAS.items():
        frames = [solid((255 * (i % 2),) * 3) for i in range(count)]
        out = combine(name, frames)
        assert out.mode == "RGBA"
        assert out.size == (20, 20)


def test_gif_overlay_takes_gif_frame_first():
    gif, image = solid((0, 0, 0)), solid((255, 255, 255))
    expected = f2_frame(gif, image, THRESHOLD)
    got = combine("GIF overlay (f2)", [image, gif])  # slot 1 is the picture, slot 2 the GIF
    assert got.tobytes() == expected.tobytes()


def test_palette_changes_each_formula_output():
    from colors import CLASSIC, SMOKE
    for name, (count, _) in FORMULAS.items():
        frames = [solid((255 * (i % 2),) * 3) for i in range(count)]
        default = combine(name, frames, CLASSIC)
        mono = combine(name, frames, SMOKE)
        assert default.tobytes() != mono.tobytes(), name


def test_default_palette_is_used_when_none_given():
    from colors import CLASSIC
    frames = [solid((255, 255, 255)), solid((0, 0, 0))]
    assert combine("Dual vertical splicer", frames).tobytes() == \
        combine("Dual vertical splicer", frames, CLASSIC).tobytes()


def _opaque_columns(image):
    """Count columns in row 0 that have any visible pixel."""
    alpha = image.getchannel("A")
    return sum(1 for x in range(image.width) if alpha.getpixel((x, 0)) > 0)


def test_line_spacing_controls_dual_splicer_density():
    frames = [solid((255, 255, 255)), solid((0, 0, 0))]
    dense = combine("Dual vertical splicer", frames, line_spacing=2)
    sparse = combine("Dual vertical splicer", frames, line_spacing=8)
    assert _opaque_columns(sparse) < _opaque_columns(dense)


def test_default_line_spacing_is_two():
    frames = [solid((255, 255, 255)), solid((0, 0, 0))]
    assert combine("Dual vertical splicer", frames).tobytes() == \
        combine("Dual vertical splicer", frames, line_spacing=2).tobytes()


def test_dual_horizontal_alternates_line_sets_by_row():
    frames = [solid((0, 0, 0), (12, 12)), solid((255, 255, 255), (12, 12))]
    from colors import CLASSIC
    out = combine("Dual horizontal splicer", frames, CLASSIC, 2)
    rows = [{px for px in (out.getpixel((x, y)) for x in range(out.width)) if px[3] != 0} for y in range(out.height)]
    assert all(len(colors) == 1 for colors in rows)   # every row is one color
    assert rows[0] != rows[1]                          # neighbouring rows come from different sets
    assert rows[0] == rows[2]                          # the pattern repeats every two rows


def test_line_thickness_widens_dual_splicer_stripes():
    frames = [solid((255, 255, 255)), solid((0, 0, 0))]
    thin = combine("Dual vertical splicer", frames, line_spacing=8, line_thickness=1)
    thick = combine("Dual vertical splicer", frames, line_spacing=8, line_thickness=3)
    assert _opaque_columns(thick) > _opaque_columns(thin)
