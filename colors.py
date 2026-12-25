from dataclasses import dataclass

white = (255, 255, 255)
black = (0, 0, 0)
red = (255, 0, 0)
blue = (0, 0, 255)
green = (0, 255, 0)
orange = (255, 165, 0)
dark_red = (139, 0, 0)
dark_blue = (0, 0, 139)
dark_green = (0, 139, 0)
dark_orange = (255, 140, 0)


@dataclass(frozen=True)
class Palette:
    """The line colors the formulas draw with. White and black stay fixed."""
    name: str
    red: tuple
    blue: tuple
    green: tuple
    orange: tuple
    dark_red: tuple
    dark_blue: tuple
    dark_green: tuple
    dark_orange: tuple


CLASSIC = Palette(
    "Classic",
    red=red, blue=blue, green=green, orange=orange,
    dark_red=dark_red, dark_blue=dark_blue, dark_green=dark_green, dark_orange=dark_orange,
)

OCEAN = Palette(
    "Ocean",
    red=(0, 180, 200), blue=(0, 80, 180), green=(120, 220, 255), orange=(0, 140, 140),
    dark_red=(0, 100, 120), dark_blue=(0, 40, 100), dark_green=(40, 120, 160), dark_orange=(0, 90, 90),
)

SUNSET = Palette(
    "Sunset",
    red=(255, 80, 0), blue=(200, 0, 90), green=(255, 200, 0), orange=(255, 140, 60),
    dark_red=(150, 30, 0), dark_blue=(110, 0, 50), dark_green=(160, 110, 0), dark_orange=(170, 70, 20),
)

SMOKE = Palette(
    "Smoke",
    red=(200, 200, 200), blue=(150, 150, 150), green=(230, 230, 230), orange=(120, 120, 120),
    dark_red=(90, 90, 90), dark_blue=(60, 60, 60), dark_green=(40, 40, 40), dark_orange=(100, 100, 100),
)

MIDNIGHT = Palette(
    "Midnight",
    red=(255, 0, 51), blue=(0, 51, 255), green=(10, 10, 10), orange=(255, 255, 255),
    dark_red=(255, 0, 51), dark_blue=(0, 51, 255), dark_green=(10, 10, 10), dark_orange=(255, 255, 255),
)

FOREST = Palette(
    "Forest",
    red=(220, 231, 117), blue=(0, 77, 64), green=(124, 179, 66), orange=(198, 255, 0),
    dark_red=(220, 231, 117), dark_blue=(0, 77, 64), dark_green=(124, 179, 66), dark_orange=(198, 255, 0),
)

# Pure black and white lines. White lines vanish on the white preview background, so the
# result shows only the black stripes there; they are visible on a dark background.
NOIR = Palette(
    "Noir",
    red=black, blue=black, green=white, orange=white,
    dark_red=black, dark_blue=black, dark_green=white, dark_orange=white,
)

PALETTES = {p.name: p for p in (CLASSIC, OCEAN, SUNSET, SMOKE, MIDNIGHT, FOREST, NOIR)}
