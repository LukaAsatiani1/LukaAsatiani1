"""The hero banner: Big Sword Energy's title-screen "rune sky" aurora, ported to numpy and
recoloured purple, with the name on top and the about-me cards floating on the same sky below,
rendered to one seamless looping WebP.

Every time term of the original is made periodic over LOOP seconds so it loops without a seam:
the aurora drifts across a horizontally wrapped noise lattice, and the bands and the stars use
whole cycles.

    python runesky.py
"""

import textwrap
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import pixel as px
from cards import ABOUT

OUT = Path(__file__).resolve().parent.parent / "assets"
SCALE = 2  # the menu draws with --scale: 2
W = 480  # logical pixels
HERO_H = 170
CARD_W, CARD_H, GAP, MARGIN = 214, 96, 12, 20
ABOUT_Y = HERO_H + 8  # "ABOUT ME" label
CARDS_Y = ABOUT_Y + 24
H = CARDS_Y + 2 * CARD_H + GAP + 20
FPS = 12  # the shader only redraws 12 times a second
LOOP = 12.0  # seconds
TAU = 2 * np.pi
FONT = "C:/Windows/Fonts/CascadiaMono.ttf"

# purple ramp for the aurora sky (the original runs navy to teal)
LEVELS = np.array([(7, 5, 16), (14, 9, 30), (26, 14, 50), (48, 22, 84), (88, 40, 140), (176, 112, 236)], float)
INK = (18, 10, 30)
CARD = np.array((20, 12, 41), float)
EDGE = (44, 28, 82)


def h(ix: np.ndarray, iy: np.ndarray) -> np.ndarray:
    q = np.stack([ix + 65536.0, iy + 65536.0])
    v = np.sin(q[0] * 127.1 + q[1] * 311.7) * 43758.5453
    return v - np.floor(v)


def vn(p: tuple[np.ndarray, np.ndarray], wrap: int) -> np.ndarray:
    """Value noise whose lattice repeats every `wrap` cells in x, so a drift of `wrap` loops."""
    x, y = p
    ix, iy = np.floor(x), np.floor(y)
    fx, fy = x - ix, y - iy
    ux, uy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    i0, i1 = np.mod(ix, wrap), np.mod(ix + 1, wrap)
    a, b = h(i0, iy), h(i1, iy)
    c, d = h(i0, iy + 1), h(i1, iy + 1)
    return (a + (b - a) * ux) + ((c + (d - c) * ux) - (a + (b - a) * ux)) * uy


def fbm(x: np.ndarray, y: np.ndarray, wrap: int) -> np.ndarray:
    # integer octave multipliers keep every octave periodic with the base one
    return (vn((x, y), wrap) * 0.5 + vn((x * 2 + 17 * wrap, y * 2.03 + 17), wrap * 2) * 0.27
            + vn((x * 4 + 31 * wrap, y * 4.1 - 31), wrap * 4) * 0.15 + vn((x * 8 + 7 * wrap, y * 8.3 + 7), wrap * 8) * 0.08)


def mix(a, b, t):
    t = np.asarray(t, float)[..., None] if np.ndim(t) else t
    return a + (b - a) * t


class RuneSky:
    def __init__(self):
        ys, xs = np.mgrid[0:H, 0:W].astype(float)
        self.x, self.y = xs, ys
        bx, by = np.mod(xs, 2), np.mod(ys, 2)
        self.bayer = np.where(by < 0.5, np.where(bx < 0.5, 0.125, 0.625), np.where(bx < 0.5, 0.875, 0.375))
        self.n = (h(xs, ys) - 0.5) * 0.3
        st = h(np.floor(xs / 3), np.floor(ys / 3))
        self.star = (st > 0.985) & (np.mod(xs, 3) < 1) & (np.mod(ys, 3) < 1)
        self.st = st
        self.wrap = int(np.ceil(W * 0.006)) + 1

    def frame(self, tau: float) -> np.ndarray:
        x, y = self.x, self.y
        drift = self.wrap * tau
        au = fbm(x * 0.006 + drift, y * 0.02 + 0.6 * np.sin(TAU * tau), self.wrap)
        # the original band behind the name, and a second, softer one behind the cards
        b1 = np.exp(-(((y / HERO_H - 0.38 - 0.12 * np.sin(x * 0.008 + TAU * tau)) * 4.0) ** 2))
        b2 = 0.7 * np.exp(-((((y - CARDS_Y) / HERO_H - 0.55 - 0.15 * np.sin(x * 0.006 - TAU * tau + 2)) * 2.6) ** 2))
        lv = 0.7 + (1.0 - y / H) * 0.5 + (b1 + b2) * au * 5.0 + self.n + self.bayer
        c = LEVELS[np.clip(np.floor(lv), 0, 5).astype(int)]
        tw = np.round((0.5 + 0.5 * np.sin(TAU * 6 * tau + self.st * 90)) * 3) / 3
        star = mix(np.array((120, 110, 180), float), np.array((255, 246, 255), float), tw)
        return np.where(self.star[..., None], star, c)


def stamp(img: np.ndarray, text: str, x: int, y: int, s: int, color, shadow=INK) -> None:
    """Pixel-font text with a one-pixel ink outline, like the game's HUD labels."""
    mask = np.zeros(img.shape[:2], bool)
    for i, ch in enumerate(text.upper()):
        g = px.FONT.get(ch, px.FONT["?"])
        for r, row in enumerate(g):
            for cc, v in enumerate(row):
                if v == "#":
                    gx, gy = x + (i * px.ADVANCE + cc) * s, y + r * s
                    mask[gy:gy + s, gx:gx + s] = True
    edge = np.zeros_like(mask)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1)):
        edge |= np.roll(np.roll(mask, dy, 0), dx, 1)
    img[edge & ~mask] = shadow
    img[mask] = color


def centered(img: np.ndarray, text: str, y: int, s: int, color) -> None:
    stamp(img, text, (W - (len(text) * px.ADVANCE - 1) * s) // 2, y, s, color)


def hex_rgb(c: str) -> tuple[int, int, int]:
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def card_slots() -> list[tuple[int, int]]:
    return [(MARGIN + (i % 2) * (CARD_W + GAP), CARDS_Y + (i // 2) * (CARD_H + GAP)) for i in range(len(ABOUT))]


def draw_cards(img: np.ndarray) -> None:
    """Translucent cards on the sky (logical pixels): the aurora still glows through them."""
    stamp(img, "ABOUT ME", MARGIN, ABOUT_Y, 2, (255, 255, 255))
    for (x, y), (title, icon, col, _, _) in zip(card_slots(), ABOUT):
        rgb = hex_rgb(col)
        img[y:y + CARD_H, x:x + CARD_W] = img[y:y + CARD_H, x:x + CARD_W] * 0.14 + CARD * 0.86
        img[y:y + CARD_H, x] = EDGE
        img[y:y + CARD_H, x + CARD_W - 1] = EDGE
        img[y + CARD_H - 1, x:x + CARD_W] = EDGE
        img[y:y + 2, x:x + CARD_W] = rgb
        for cx, cy in ((x, y), (x + CARD_W - 3, y), (x, y + CARD_H - 3), (x + CARD_W - 3, y + CARD_H - 3)):
            img[cy:cy + 3, cx:cx + 3] = rgb
        img[y + 10:y + 34, x + 10:x + 32] = (30, 18, 56)
        for r, row in enumerate(px.ICONS[icon]):
            for k, v in enumerate(row):
                if v == "#":
                    img[y + 15 + r * 2:y + 17 + r * 2, x + 16 + k * 2:x + 18 + k * 2] = rgb
        stamp(img, title, x + 42, y + 15, 2, rgb)


def card_text_layer() -> Image.Image:
    """Card body copy at full output resolution, in a real monospace face for readability."""
    layer = Image.new("RGBA", (W * SCALE, H * SCALE), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    font = ImageFont.truetype(FONT, 15)
    for (x, y), (*_, body) in zip(card_slots(), ABOUT):
        for li, line in enumerate(textwrap.wrap(body, 44)):
            d.text((x * SCALE + 20, y * SCALE + 82 + li * 21), line, font=font, fill=(214, 202, 242, 255))
    return layer


def main() -> None:
    sky = RuneSky()
    text = card_text_layer()
    frames = []
    n = int(LOOP * FPS)
    for f in range(n):
        img = sky.frame(f / n)
        centered(img, "LUKA ASATIANI", 30, 5, (255, 255, 255))
        centered(img, "BACKEND / FULLSTACK ENGINEER", 84, 2, (255, 206, 250))
        centered(img, "AI GAME DEV  (TRYING TO DO IT, LOL)", 110, 1, (190, 170, 235))
        centered(img, "8+ YEARS WRITING SOFTWARE", 136, 1, (255, 210, 90))
        draw_cards(img)
        big = Image.fromarray(img.astype(np.uint8)).resize((W * SCALE, H * SCALE), Image.NEAREST)
        big.paste(text, (0, 0), text)
        frames.append(big)

    OUT.mkdir(exist_ok=True)
    # lossless animated WebP: ~6x smaller than a GIF and every pixel stays exact
    path = OUT / "hero.webp"
    frames[0].save(path, "WEBP", save_all=True, append_images=frames[1:], lossless=True,
                   duration=round(1000 / FPS), loop=0, method=4)
    print(f"hero.webp {path.stat().st_size / 1024:.0f} KB, {W * SCALE}x{H * SCALE}, {n} frames")


if __name__ == "__main__":
    main()
