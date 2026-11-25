"""Project cards for the profile README, plus the about-me card copy that runesky.py draws on the sky.

    python cards.py
"""

import textwrap
from html import escape

import pixel as px
from build import DIM, EDGE, GOLD, GREENS, INK, LAV, OUT, PINK, VOID, frame, svg

CYAN = "#7fe3ff"
CARD = "#140c29"

# ------------------------------------------------------------------ about

ABOUT = [
    ("8+ YEARS", "bolt", GOLD, "years",
     "Writing software for 8+ years, and building production systems full time for 5+. "
     "From requirements and integration design with international clients all the way to production."),
    ("BACKEND FIRST", "gear", PINK, "stack",
     "Node.js, TypeScript and NestJS, mostly in iGaming: segmentation systems, rule engines, "
     "reward engines, real-time leaderboards and sports data platforms."),
    ("WHAT I ENJOY", "planet", CYAN, "love",
     "Distributed systems, event-driven architecture, databases, and backend problems "
     "where performance actually matters. Redis, PostgreSQL, Kafka, AWS."),
    ("RIGHT NOW", "rocket", GREENS[3], "now",
     "Growing deeper into system design and backend architecture by day. "
     "By night: building games with AI and seeing how far one developer can push it."),
]


def wrap(text: str, width: int) -> list[str]:
    return textwrap.wrap(text, width)


def card(b: list[str], x: int, y: int, w: int, h: int, col: str, delay: float) -> None:
    b.append(f'<g class="in" style="animation-delay:{delay:.2f}s">'
             f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{CARD}" stroke="{EDGE}" stroke-width="2"/>'
             f'<rect x="{x}" y="{y}" width="{w}" height="4" fill="{col}"/>'
             f'<rect x="{x}" y="{y + h - 4}" width="{w}" height="4" fill="#0b0716"/>'
             + "".join(f'<rect x="{cx}" y="{cy}" width="6" height="6" fill="{col}"/>'
                       for cx, cy in ((x, y), (x + w - 6, y), (x, y + h - 6), (x + w - 6, y + h - 6)))
             + "</g>")


CSS = """
.in{opacity:0;animation:in .45s steps(3) forwards}
@keyframes in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.float{animation:float 2.6s ease-in-out infinite alternate}
@keyframes float{to{transform:translateY(-3px)}}
.blink{animation:blink 1.2s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
"""


# --------------------------------------------------------------- projects

PW, PH = 490, 430


def chips(b: list[str], x: int, y: int, items: list[str], col: str) -> None:
    for it in items:
        w = len(it) * 7.2 + 18
        b.append(f'<rect x="{x}" y="{y}" width="{w:.0f}" height="22" fill="none" stroke="{col}" stroke-opacity=".6"/>'
                 f'<text x="{x + w / 2:.0f}" y="{y + 15}" fill="{col}" font-size="12" text-anchor="middle">{escape(it)}</text>')
        x += w + 8


def history() -> str:
    n, cell = 22, 15
    rows = [
        ("POSITION", "1101101110110011101011"),
        ("WHITE 2500+", "1011101010111011100111"),
        ("BLACK WON", "0111100110101011101101"),
    ]
    res = "".join("1" if all(r[1][k] == "1" for r in rows) else "0" for k in range(n))
    hits = [k for k in range(n) if res[k] == "1"]
    loop = 6.0
    css = CSS + f"""
.scan{{animation:scan {loop}s linear infinite}}
@keyframes scan{{0%{{transform:translateX(0)}}60%,100%{{transform:translateX({n * cell}px)}}}}
.hit{{opacity:0;animation:hit {loop}s steps(1) infinite}}
@keyframes hit{{0%{{opacity:0}}100%{{opacity:1}}}}
"""
    for k in hits:
        p = (k + 0.5) / n * 60
        css += f".h{k}{{animation-name:h{k}}}@keyframes h{k}{{0%,{p:.1f}%{{opacity:0}}{p + 0.1:.1f}%,95%{{opacity:1}}100%{{opacity:0}}}}"
    head, tail = frame(PW, PH, "h")
    b = [head]
    b.append(px.text("A BIT OF HISTORY", 28, 28, 3, INK))
    b.append(f'<rect x="{PW - 92}" y="24" width="64" height="24" fill="{GREENS[3]}" opacity=".16"/>'
             f'<g class="blink"><rect x="{PW - 84}" y="33" width="6" height="6" fill="{GREENS[3]}"/></g>'
             + px.text("LIVE", PW - 72, 32, 2, GREENS[3]))
    b.append(f'<text x="28" y="74" fill="{DIM}" font-size="13">chess history’s games to explore / chess as set math</text>')
    # bitmap intersection demo
    gx, gy = 128, 96
    for ri, (label, bits) in enumerate(rows + [("= RESULT", res)]):
        y = gy + ri * 24 + (8 if ri == 3 else 0)
        b.append(f'<text x="28" y="{y + 11}" fill="{GOLD if ri == 3 else "#cfc4ee"}" font-size="11">{label}</text>')
        for k, bit in enumerate(bits):
            x = gx + k * cell
            if ri < 3:
                b.append(f'<rect x="{x}" y="{y}" width="{cell - 3}" height="{cell - 3}" rx="2" fill="{LAV if bit == "1" else "#21173d"}"/>')
            else:
                b.append(f'<rect x="{x}" y="{y}" width="{cell - 3}" height="{cell - 3}" rx="2" fill="#21173d"/>')
                if bit == "1":
                    b.append(f'<rect class="hit h{k}" x="{x}" y="{y}" width="{cell - 3}" height="{cell - 3}" rx="2" fill="{GOLD}"/>')
    b.append(f'<rect x="{gx}" y="{gy + 3 * 24}" width="{n * cell - 3}" height="2" fill="{EDGE}"/>')
    b.append(f'<rect class="scan" x="{gx - 2}" y="{gy - 4}" width="3" height="{4 * 24 + 12}" fill="{PINK}"/>')
    body = ("Every position, player, result, rating, opening and board property is a Roaring Bitmap "
            "of game IDs. A search is a few bitmap intersections instead of a scan over millions of "
            "games. Search engine in PostgreSQL procedures, PGN parsing and the app in Rust. The "
            "first bit of ChessBitBase, and where it all started.")
    for li, line in enumerate(wrap(body, 52)):
        b.append(f'<text x="28" y="{232 + li * 20}" fill="#cfc4ee" font-size="13.5">{escape(line)}</text>')
    chips(b, 28, 362, ["Rust", "Leptos", "PostgreSQL", "pg_roaringbitmap"], LAV)
    b.append(f'<text x="{PW - 28}" y="410" fill="{PINK}" font-size="13" text-anchor="end">history.chessbitbase.app ▸</text>')
    b.append(tail)
    return svg(PW, PH, "".join(b), css, "A Bit of History: chess history's games, searched as Roaring Bitmaps")


def live_badge(b: list[str]) -> None:
    b.append(f'<rect x="{PW - 92}" y="24" width="64" height="24" fill="{GREENS[3]}" opacity=".16"/>'
             f'<g class="blink"><rect x="{PW - 84}" y="33" width="6" height="6" fill="{GREENS[3]}"/></g>'
             + px.text("LIVE", PW - 72, 32, 2, GREENS[3]))


def body_text(b: list[str], text: str, y: int) -> None:
    for li, line in enumerate(wrap(text, 52)):
        b.append(f'<text x="28" y="{y + li * 20}" fill="#cfc4ee" font-size="13.5">{escape(line)}</text>')


# the bits of ChessBitBase, each its own app on its own subdomain
BITS = [("HISTORY", "chess", LAV, "history."), ("INFINITY", "loop", CYAN, "infinity."), ("VARIETY", "star", PINK, "variants.")]


def chessbitbase() -> str:
    """The umbrella: one home for many chess experiments."""
    loop = len(BITS) * 1.2
    css = CSS + f"""
.sel{{opacity:0;animation:sel {loop}s steps(1) infinite}}
@keyframes sel{{0%{{opacity:1}}{100 / len(BITS):.2f}%{{opacity:0}}100%{{opacity:0}}}}
"""
    head, tail = frame(PW, PH, "c")
    b = [head, px.text("CHESSBITBASE", 28, 28, 3, INK)]
    live_badge(b)
    b.append(f'<text x="28" y="74" fill="{DIM}" font-size="13">one home for many chess experiments</text>')
    tw, th, gap = 134, 118, 16
    for i, (name, icon, col, sub) in enumerate(BITS):
        x, y = 28 + i * (tw + gap), 94
        b.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" fill="#140c29" stroke="{col}" stroke-opacity=".45" stroke-width="2"/>'
                 f'<rect x="{x}" y="{y}" width="{tw}" height="4" fill="{col}"/>')
        b.append(f'<g class="float" style="animation-delay:{i * 0.4:.1f}s">{px.sprite(px.ICONS[icon], {"#": col}, x + tw / 2 - 12, y + 18, 5)}</g>')
        b.append(px.text("A BIT OF", x + tw / 2, y + 66, 1, DIM, anchor="middle"))
        b.append(px.text(name, x + tw / 2, y + 80, 2, col, anchor="middle"))
        b.append(f'<text x="{x + tw / 2}" y="{y + th - 10}" fill="{DIM}" font-size="10.5" text-anchor="middle">{sub}</text>')
        b.append(f'<rect class="sel" style="animation-delay:{i * 1.2:.1f}s" x="{x - 3}" y="{y - 3}" width="{tw + 6}" height="{th + 6}" fill="none" stroke="{GOLD}" stroke-width="3"/>')
    body_text(b, "Built solo in Rust, from an unconventional idea to a deployed product: a family of "
                 "chess apps with shared accounts, live play over WebSockets and engine analysis. "
                 "Each bit is its own app on its own subdomain, served by Caddy behind Cloudflare.", 252)
    chips(b, 28, 362, ["Rust", "WebSockets", "PostgreSQL", "Docker", "Cloudflare"], LAV)
    b.append(f'<text x="{PW - 28}" y="410" fill="{PINK}" font-size="13" text-anchor="end">chessbitbase.app ▸</text>')
    b.append(tail)
    return svg(PW, PH, "".join(b), css, "ChessBitBase: one home for many chess experiments, built solo in Rust")


def mini_board(x: float, y: float, seed: int, sq: int = 8) -> str:
    """A tiny 4x4 board with a few pieces: one book in the library."""
    import random
    rng = random.Random(seed)
    out = []
    for r in range(4):
        for c in range(4):
            out.append(f'<rect x="{x + c * sq}" y="{y + r * sq}" width="{sq}" height="{sq}" fill="{"#3a2d66" if (r + c) % 2 else "#251a45"}"/>')
    for _ in range(rng.randint(2, 4)):
        c, r = rng.randrange(4), rng.randrange(4)
        out.append(f'<rect x="{x + c * sq + 2}" y="{y + r * sq + 2}" width="{sq - 4}" height="{sq - 4}" fill="{rng.choice(["#efe8ff", "#0b0716"])}"/>')
    return "".join(out)


def infinity() -> str:
    """A Bit of Infinity: the Library of Babel in chess, one endless canvas of boards."""
    pitch, cols_period, rows = 44, 4, 3
    loop = 7.0
    css = CSS + f"""
.pan{{animation:pan {loop}s linear infinite}}
@keyframes pan{{to{{transform:translateX(-{pitch * cols_period}px)}}}}
.found{{animation:found 1.4s ease-in-out infinite alternate}}
@keyframes found{{to{{opacity:.45}}}}
"""
    head, tail = frame(PW, PH, "i")
    b = [head, px.text("A BIT OF INFINITY", 28, 28, 3, INK)]
    live_badge(b)
    b.append(f'<text x="28" y="74" fill="{DIM}" font-size="13">the library of babel in chess</text>')
    # an endless wall of boards that repeats every few columns, so it pans forever
    wx, wy, ww, wh = 28, 94, PW - 56, rows * pitch - 4
    b.append(f'<defs><clipPath id="wall"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}"/></clipPath></defs>')
    boards = []
    for col in range(ww // pitch + cols_period + 2):
        for r in range(rows):
            boards.append(mini_board(wx + col * pitch, wy + r * pitch, (col % cols_period) * 7 + r))
    b.append(f'<g clip-path="url(#wall)"><g class="pan">{"".join(boards)}</g></g>')
    # one board in the middle is yours: discovered, with its address
    fx, fy = wx + 4 * pitch - 4, wy + pitch - 4
    b.append(f'<rect class="found" x="{fx}" y="{fy}" width="40" height="40" fill="none" stroke="{GOLD}" stroke-width="3"/>'
             f'<rect x="{fx + 46}" y="{fy + 8}" width="176" height="24" fill="#0b0716" stroke="{GOLD}" stroke-opacity=".5"/>'
             f'<text x="{fx + 54}" y="{fy + 24}" fill="{GOLD}" font-size="11.5">address 7f3a…c91 · discovered</text>')
    body_text(b, "Every possible board arrangement has an address on one endless canvas, and the "
                 "address gives the board back. Pan across 1,200 boards at 131 fps, be the first to "
                 "discover a position, leave notes, build collections and trails, and play the games "
                 "and puzzles you find there.", 252)
    chips(b, 28, 362, ["Rust", "Canvas 2D", "WebSockets", "PostgreSQL"], CYAN)
    b.append(f'<text x="{PW - 28}" y="410" fill="{PINK}" font-size="13" text-anchor="end">infinity.chessbitbase.app ▸</text>')
    b.append(tail)
    return svg(PW, PH, "".join(b), css, "A Bit of Infinity: the Library of Babel in chess, every board arrangement on one endless canvas")



# each prototype tile: its own palette and mini icon, like a shelf of cartridges
SHELF = [
    ("planet", "#0d2b3a", "#5ee6ff"), ("sword", "#2b0d1f", "#ff6fb5"), ("block", "#1f2b0d", "#a8ff5e"),
    ("chess", "#1e1238", "#c9a8ff"), ("eye", "#2b1d0d", "#ffb35e"), ("star", "#0d1f2b", "#ffe45e"),
    ("gear", "#2b0d0d", "#ff7a6b"), ("bolt", "#0d2b22", "#5effc1"), ("crown", "#22102e", "#ff9cf5"),
    ("rocket", "#101a33", "#8fb4ff"), ("loop", "#2b2410", "#ffd25a"), ("trash", "#1a2b2b", "#9ff0e8"),
]


def nebitula() -> str:
    cols, tw, th, g = 6, 64, 60, 10
    loop = len(SHELF) * 0.5
    css = CSS + f"""
.sel{{opacity:0;animation:sel {loop}s steps(1) infinite}}
@keyframes sel{{0%{{opacity:1}}{100 / len(SHELF):.2f}%{{opacity:0}}100%{{opacity:0}}}}
"""
    head, tail = frame(PW, PH, "n")
    b = [head]
    b.append(px.text("NEBITULA GAMES", 28, 28, 3, INK))
    b.append(f'<text x="28" y="74" fill="{DIM}" font-size="13">my indie game label / dozens of prototypes</text>')
    x0, y0 = 28, 92
    for i, (icon, bg, fg) in enumerate(SHELF):
        x = x0 + (i % cols) * (tw + g + 1)
        y = y0 + (i // cols) * (th + g)
        b.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" fill="{bg}" stroke="{fg}" stroke-opacity=".35" stroke-width="2"/>'
                 f'<rect x="{x}" y="{y + th - 8}" width="{tw}" height="8" fill="{fg}" opacity=".25"/>')
        b.append(f'<g class="float" style="animation-delay:{i * 0.21:.2f}s">{px.sprite(px.ICONS[icon], {"#": fg}, x + 20, y + 12, 5)}</g>')
        b.append(f'<rect class="sel" style="animation-delay:{i * 0.5:.1f}s" x="{x - 3}" y="{y - 3}" width="{tw + 6}" height="{th + 6}" fill="none" stroke="{GOLD}" stroke-width="3"/>')
    body = ("Small and medium game prototypes built with AI as a co-developer. Every one has its own "
            "art style and its own core mechanic: voxel dioramas, pixel art, box-modelled 3D, ink, "
            "chess hybrids, physics toys. Testing how far one developer plus AI can go.")
    for li, line in enumerate(wrap(body, 52)):
        b.append(f'<text x="28" y="{252 + li * 20}" fill="#cfc4ee" font-size="13.5">{escape(line)}</text>')
    chips(b, 28, 362, ["TypeScript", "three.js", "Rust", "Bevy", "Blender"], PINK)
    b.append(f'<text x="{PW - 28}" y="410" fill="{PINK}" font-size="13" text-anchor="end">github.com/NeBITula ▸</text>')
    b.append(tail)
    return svg(PW, PH, "".join(b), css, "NeBITula Games: dozens of AI-built game prototypes")


def main() -> None:
    for name, data in {"project-chessbitbase.svg": chessbitbase(), "project-history.svg": history(), "project-infinity.svg": infinity(),
                       "project-nebitula.svg": nebitula()}.items():
        (OUT / name).write_text(data, encoding="utf-8")
        print(f"{name:26} {len(data) / 1024:6.1f} KB")


if __name__ == "__main__":
    main()
