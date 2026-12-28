"""Builds theme.css from src: styles, icons and embedded fonts."""
import base64
from io import BytesIO
from pathlib import Path

from fontTools import subset
from fontTools.merge import Merger
from fontTools.pens.basePen import BasePen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

SRC = Path(__file__).parent / "src"


def path(d, attrs=""):
    return f"<path d='{d}'{attrs}/>" if d else ""


def svg(size, body, attrs=""):
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {size} {size}'{attrs}>{body}</svg>"


def two_tone_icons():
    stroke = " fill='none' stroke='%23000' stroke-width='1.5' stroke-linecap='square'"
    fill = " fill='%23000' stroke='none' fill-rule='evenodd'"
    dim = " opacity='.5'"
    for line in (SRC / "icons-two-tone.txt").read_text().splitlines():
        head, main, detail, main_fill, detail_fill = ([p.strip() for p in line.split("|")] + [""] * 4)[:5]
        body = path(main) + path(detail, dim) + path(main_fill, fill) + path(detail_fill, fill + dim)
        yield head, svg(18, body, stroke)


class ShortPen(BasePen):
    """Writes a glyph as a compact SVG path: whole numbers, relative commands, smooth curves as t."""

    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.d, self.at, self.last, self.control = "", (0, 0), "", None

    def add(self, command, *numbers):
        text = "".join(f" {n}" if i and n >= 0 else str(n) for i, n in enumerate(numbers))
        if command != self.last:
            self.d += command + text
        else:
            self.d += text if text.startswith("-") else " " + text
        self.last, self.control = command, None

    def move(self, p):
        x, y = round(p[0]), round(p[1])
        step = x - self.at[0], y - self.at[1]
        self.at = x, y
        return step

    def _moveTo(self, p):
        self.add("m", *self.move(p))
        self.start = self.at

    def _lineTo(self, p):
        dx, dy = self.move(p)
        if dx and dy:
            self.add("l", dx, dy)
        elif dx:
            self.add("h", dx)
        elif dy:
            self.add("v", dy)

    def _qCurveToOne(self, control, p):
        x, y = self.at
        cx, cy = round(control[0]), round(control[1])
        smooth = self.control and (2 * x - self.control[0], 2 * y - self.control[1])
        step = self.move(p)
        if smooth and abs(smooth[0] - cx) <= 1 and abs(smooth[1] - cy) <= 1:
            self.add("t", *step)
            self.control = smooth
        else:
            self.add("q", cx - x, cy - y, *step)
            self.control = cx, cy

    def _closePath(self):
        self.d += "z"
        self.at, self.last, self.control = self.start, "z", None


def unix_icons():
    font = TTFont(SRC / "fonts/jetbrains-mono-latin-600-normal.woff2")
    glyphs, chars, units = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm
    grid = 10  # path units per icon pixel
    for line in (SRC / "icons-unix.txt").read_text().splitlines():
        head, text = line.split(" | ", 1)
        size = (18 if len(text) == 1 else 14.5) * grid
        pen = ShortPen(glyphs)
        for i, char in enumerate(text):
            x = 9 * grid + 0.6 * size * (i - len(text) / 2)
            scale = size / units
            glyphs[chars[ord(char)]].draw(TransformPen(pen, (scale, 0, 0, -scale, x, 9 * grid + 0.33 * size)))
        yield head, svg(18 * grid, path(pen.d))


def by_class(icons):
    names = [(name, image) for head, image in icons for name in head.split()]
    assert len(names) == len(dict(names)), "duplicate icon"
    return dict(names)


def icons():
    two_tone, unix = by_class(two_tone_icons()), by_class(unix_icons())
    assert unix.keys() <= two_tone.keys(), "Unix icon without a two-tone one"
    groups = {}
    for name, image in two_tone.items():
        groups.setdefault((image, unix.get(name)), []).append(f".{name}")
    every = f"body:not(.lp-default-icons) svg.svg-icon:is({', '.join(f'.{name}' for name in two_tone)})"
    css = (
        "\n/* ---------- Icons, generated from src/icons-two-tone.txt and src/icons-unix.txt ---------- */\n\n"
        "svg.svg-icon {\n  --lp-icon: var(--lp-two-tone);\n}\n\n"
        ".lp-unix-icons svg.svg-icon {\n  --lp-icon: var(--lp-unix, var(--lp-two-tone));\n}\n\n"
        f"{every} {{\n  background-color: currentcolor;\n"
        "  -webkit-mask: var(--lp-icon) center / contain no-repeat;\n"
        "  mask: var(--lp-icon) center / contain no-repeat;\n}\n\n"
        f"{every} > * {{\n  display: none;\n}}\n\n"
    )
    for (image, shorthand), classes in groups.items():
        css += f'{", ".join(classes)} {{\n  --lp-two-tone: url("data:image/svg+xml,{image}");\n'
        css += f'  --lp-unix: url("data:image/svg+xml,{shorthand}");\n}}\n' if shorthand else "}\n"
    return css


def embed(weight):
    """One font per weight, without ligatures and hinting. Every character stays."""
    options = subset.Options(hinting=False, layout_features=["ccmp", "locl"])
    parts = []
    for name in ("latin", "latin-ext"):
        font = subset.load_font(SRC / f"fonts/jetbrains-mono-{name}-{weight}-normal.woff2", options)
        subsetter = subset.Subsetter(options)
        subsetter.populate(unicodes=font.getBestCmap())
        subsetter.subset(font)
        font.flavor = None
        made = font["head"].modified
        parts.append(BytesIO())
        font.save(parts[-1])
        parts[-1].seek(0)
    font = Merger().merge(parts)
    font.flavor, font.recalcTimestamp = "woff2", False
    font["head"].created = font["head"].modified = made  # same input, same file
    data = BytesIO()
    font.save(data)
    return base64.b64encode(data.getvalue()).decode()


def fonts():
    css = "\n/* JetBrains Mono, Copyright 2020 The JetBrains Mono Project Authors, SIL Open Font License 1.1 */\n"
    for weight in (400, 600):
        css += (
            f'@font-face {{\n  font-family: "Theme Mono";\n  font-weight: {weight};\n'
            f'  src: url("data:font/woff2;base64,{embed(weight)}") format("woff2");\n}}\n'
        )
    return css


(SRC.parent / "theme.css").write_text((SRC / "theme.css").read_text() + icons() + fonts(), newline="\n")
