"""Which formulas exist, how many inputs each takes, and how frames are combined.

Kept free of tkinter so it can be unit tested. The GUI calls into this module.
"""

from colors import CLASSIC
from formulas import dual_horizontal_frame, dual_vertical_frame, f2_frame, four_way_frame

THRESHOLD = 100                 # same threshold main.py uses
SOURCE_KEYS = (1, 2, 3, 4)      # the input slots the window offers

# name -> (how many source images it takes, function taking (frames, palette, line_spacing, line_thickness))
FORMULAS = {
    "Dual vertical splicer": (2, lambda f, p, s, t: dual_vertical_frame(f[0], f[1], THRESHOLD, p, s, t)),
    "Dual horizontal splicer": (2, lambda f, p, s, t: dual_horizontal_frame(f[0], f[1], THRESHOLD, p, s, t)),
    "GIF overlay (f2)": (2, lambda f, p, s, t: f2_frame(f[1], f[0], THRESHOLD, p)),  # f2 takes the GIF frame first
    "Four-way splicer": (4, lambda f, p, s, t: four_way_frame(*f, THRESHOLD, p)),
}


def input_count(formula_name):
    return FORMULAS[formula_name][0]


def chosen_sources(sources, formula_name):
    """The source lists the formula needs, in slot order, or None if any are missing.

    `sources` maps slot number to a list of frames (or None when empty).
    """
    needed = [sources.get(n) for n in SOURCE_KEYS[:input_count(formula_name)]]
    return None if any(s is None for s in needed) else needed


def frames_at(sources, i):
    """One frame from each source for step i. Shorter sources loop."""
    return [s[i % len(s)] for s in sources]


def combine(formula_name, frames, palette=CLASSIC, line_spacing=2, line_thickness=1):
    return FORMULAS[formula_name][1](frames, palette, line_spacing, line_thickness)


def is_still(sources):
    """True when every source is a single image, so the result never changes."""
    return all(len(s) == 1 for s in sources)


def result_frames(sources, formula_name, palette=CLASSIC, line_spacing=2, line_thickness=1):
    """The full result loop. Its length is the length of the first source."""
    return [combine(formula_name, frames_at(sources, i), palette, line_spacing, line_thickness) for i in range(len(sources[0]))]
