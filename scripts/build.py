"""Builds the profile's SVG panels and the playable TOUCH GRASS page.

    cd scripts && python build.py && python runesky.py

Edit the data blocks (SKILLS, the game timeline) and rebuild. Nothing here pulls from an
external service: every pixel is generated.
"""

import json
from html import escape
from pathlib import Path

import pixel as px

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
MONO = "ui-monospace,'Cascadia Code','JetBrains Mono',Consolas,'DejaVu Sans Mono',monospace"

# palette shared with the purple rune sky
VOID = "#0b0716"
PANEL = "#120b24"
EDGE = "#2c1c52"
INK = "#efe8ff"
DIM = "#9a8cc4"
LAV = "#c9a8ff"
PINK = "#ff84e2"
GOLD = "#ffd25a"
GREENS = ["#0e4429", "#006d32", "#26a641", "#39d353"]


def svg(w: int, h: int, body: str, css: str = "", title: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>'
        f"<style>text{{font-family:{MONO}}}{css}</style>{body}</svg>"
    )


def frame(w: int, h: int, uid: str) -> tuple[str, str]:
    """Purple panel with a pixel-stepped border; returns (head, tail)."""
    head = (
        f'<defs><linearGradient id="bg{uid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#160c2e"/><stop offset="1" stop-color="{VOID}"/></linearGradient>'
        f'<clipPath id="clip{uid}"><rect x="4" y="4" width="{w - 8}" height="{h - 8}"/></clipPath></defs>'
        f'<rect x="4" y="4" width="{w - 8}" height="{h - 8}" fill="url(#bg{uid})"/>'
        f'<g clip-path="url(#clip{uid})">'
    )
    tail = (
        "</g>"
        f'<rect x="2" y="2" width="{w - 4}" height="{h - 4}" fill="none" stroke="{EDGE}" stroke-width="4"/>'
        + "".join(f'<rect x="{x}" y="{y}" width="8" height="8" fill="{LAV}"/>'
                  for x, y in ((0, 0), (w - 8, 0), (0, h - 8), (w - 8, h - 8)))
    )
    return head, tail


# =================================================================== SKILLS

# (name, years, core[, detail line]). Years confirmed by the user for TypeScript, SQL, Rust, Go, GraphQL, AWS,
# Kafka, event-driven, microservices; the rest are resume-based. core=True adds the yellow CORE tag.
SKILLS = [
    ("LANGUAGES", [("TypeScript", 6, True), ("JavaScript", 8, True), ("SQL / PL/pgSQL", 6, True),
                   ("Rust", 1, False), ("Go", 1, False)]),
    ("BACKEND", [("Node.js", 6, True), ("NestJS", 6, True), ("Apache Kafka", 6, True), ("GraphQL", 3, False),
                 ("WebSocket / SSE", 4, False)]),
    ("DATABASES", [("PostgreSQL", 6, True), ("Redis", 5, True), ("DynamoDB", 2, False)]),
    ("ARCHITECTURE", [("Event-driven systems", 6, True), ("Microservices", 6, True),
                      ("Design patterns", 6, False, "Strategy · Registry · Pipeline · Transactional outbox"), ("Multi-tenant systems", 2, False)]),
    ("CLOUD + OPS", [("AWS", 4, True, "Lambda · S3 · API Gateway · CDN · CloudFormation"), ("Serverless", 2, False), ("Docker", 5, False), ("Kubernetes", 2, False),
                     ("OpenTelemetry", 3, False), ("Jest", 5, False)]),
    ("FRONTEND + GAMES", [("React", 4, False), ("Leptos", 1, False), ("Tauri", 1, False), ("Game dev with AI", 1, False),
                          ("three.js", 1, False), ("Bevy", 1, False)]),
]
# groups laid out in rows of two; both groups in a row start at the same height, and their
# skill lines stay level too (a detail line in one column leaves the same gap in the other)
SKILL_ROWS = [
    ("LANGUAGES", "BACKEND"),
    ("DATABASES", "ARCHITECTURE"),
    ("CLOUD + OPS", "FRONTEND + GAMES"),
]
MAX_YEARS = 10


def skills() -> str:
    W = 1000
    colx = (40, 520)
    row_h, head_h, group_gap = 24, 40, 18
    shades = ["#6a3bc0", "#8b55f0", "#b48bff", "#e2ccff"]
    cell, gap = 12, 4
    by_name = dict(SKILLS)
    detail_h = 16

    def line_heights(pair: tuple[str, str]) -> list[int]:
        groups = [by_name[n] for n in pair]
        return [row_h + (detail_h if any(i < len(g) and len(g[i]) > 3 for g in groups) else 0)
                for i in range(max(len(g) for g in groups))]

    H = 96 + sum(head_h + sum(line_heights(pair)) + group_gap for pair in SKILL_ROWS) + 10
    css = """
.c{opacity:0;animation:on .25s steps(2) forwards}
@keyframes on{to{opacity:1}}
.blink{animation:blink 1.2s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
"""
    head, tail = frame(W, H, "s")
    b = [head]
    b.append(px.text("SKILLS", 40, 32, 3, INK))
    b.append(f'<text x="160" y="52" fill="{DIM}" font-size="13">one square = one year of commercial or personal use</text>')
    lg = W - 130
    for i, shade in enumerate(shades):
        b.append(f'<rect x="{lg + i * 16}" y="38" width="12" height="12" rx="2" fill="{shade}"/>')
    b.append(f'<text x="{lg - 8}" y="49" fill="{DIM}" font-size="12" text-anchor="end">fresh</text>'
             f'<text x="{lg + 68}" y="49" fill="{DIM}" font-size="12">veteran</text>')
    b.append(f'<rect x="{lg - 250}" y="37" width="40" height="15" rx="3" fill="{GOLD}"/>'
             f'<text x="{lg - 230}" y="48" fill="#1a0f2e" font-size="10" font-weight="700" text-anchor="middle">CORE</text>'
             f'<text x="{lg - 204}" y="49" fill="{DIM}" font-size="12">daily drivers</text>')
    b.append(f'<rect x="40" y="70" width="{W - 80}" height="2" fill="{EDGE}"/>')
    order = 0
    top = 96
    for pair in SKILL_ROWS:
        heights = line_heights(pair)
        for ci, name in enumerate(pair):
            x, y = colx[ci], top
            b.append(px.text(name, x, y, 2, PINK))
            y += head_h
            for i, (skill, yrs, core, *detail) in enumerate(by_name[name]):
                b.append(f'<text x="{x}" y="{y - 3}" fill="{INK}" font-size="14">{escape(skill)}</text>')
                cx0 = x + 240
                if core:
                    b.append(f'<rect x="{x + 186}" y="{y - 16}" width="40" height="15" rx="3" fill="{GOLD}"/>'
                             f'<text x="{x + 206}" y="{y - 5}" fill="#1a0f2e" font-size="10" font-weight="700" '
                             f'text-anchor="middle" letter-spacing=".5">CORE</text>')
                for k in range(MAX_YEARS):
                    if k < yrs:
                        shade = shades[min(3, k * 4 // MAX_YEARS)]
                        b.append(f'<rect class="c" style="animation-delay:{0.2 + order * 0.04 + k * 0.05:.2f}s" '
                                 f'x="{cx0 + k * (cell + gap)}" y="{y - 15}" width="{cell}" height="{cell}" rx="2" fill="{shade}"/>')
                    else:
                        b.append(f'<rect x="{cx0 + k * (cell + gap)}" y="{y - 15}" width="{cell}" height="{cell}" rx="2" fill="#1a1230"/>')
                label = f"{yrs} yr" + ("s" if yrs != 1 else "")
                b.append(f'<text x="{cx0 + MAX_YEARS * (cell + gap) + 8}" y="{y - 3}" fill="{DIM}" font-size="12">{label}</text>')
                if detail:
                    b.append(f'<text x="{x + 12}" y="{y + row_h - 9}" fill="{DIM}" font-size="11.5">{escape(detail[0])}</text>')
                y += heights[i]
                order += 1
        top += head_h + sum(heights) + group_gap
    b.append(tail)
    return svg(W, H, "".join(b), css, "Skills and years of experience")


# ================================================================ THE GAME

GW, GH = 1000, 360
COLS, ROWS, CS, STEP, GX, GY = 36, 7, 20, 25, 62, 118
LOOP, DAY_END, MOVE = 10.0, 8.4, 0.15  # the snake moves twice per generation
GREY = "#1e1836"
NB = [(1, 0), (-1, 0), (0, 1), (0, -1)]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


PATTERNS = [
    [(1, 0), (2, 1), (0, 2), (1, 2), (2, 2)],  # glider
    [(1, 0), (0, 1), (0, 2), (1, 2), (2, 2)],  # glider, other way
    [(0, 1), (1, 1), (2, 1)],  # blinker
    [(1, 0), (2, 0), (0, 1), (1, 1), (1, 2)],  # r-pentomino
    [(1, 0), (2, 0), (3, 0), (0, 1), (1, 1), (2, 1)],  # toad
]


def life(alive: list[list[int]]) -> list[list[int]]:
    """One generation of Conway's Game of Life on the graph, wrapping like a torus."""
    out = [[0] * ROWS for _ in range(COLS)]
    for c in range(COLS):
        for r in range(ROWS):
            n = sum(alive[(c + dc) % COLS][(r + dr) % ROWS] for dc in (-1, 0, 1) for dr in (-1, 0, 1) if dc or dr)
            out[c][r] = 1 if (alive[c][r] and n in (2, 3)) or (not alive[c][r] and n == 3) else 0
    return out


class SnakeSim:
    """The playable game's rules, with a bot steering the snake of empty days."""

    def __init__(self, seed: int, length: int = 4):
        import random
        self.rng = random.Random(seed)
        c0, r0 = COLS // 2, 3
        self.snake = [(c0 - i, r0) for i in range(length)]
        self.dir = (1, 0)
        self.alive = [[1 if self.rng.random() < 0.3 else 0 for _ in range(ROWS)] for _ in range(COLS)]
        for _ in range(4):
            self.alive = life(self.alive)
        for c in range(COLS):
            for r in range(ROWS):
                if any(abs(c - sc) + abs(r - sr) <= 3 for sc, sr in self.snake + [(c0 + 3, r0)]):
                    self.alive[c][r] = 0
        self.age = [[0] * ROWS for _ in range(COLS)]
        self.next = life(self.alive)
        self.drop_in = 3

    @staticmethod
    def wrap_dist(a, b):
        dc, dr = abs(a[0] - b[0]), abs(a[1] - b[1])
        return min(dc, COLS - dc) + min(dr, ROWS - dr)

    def drop(self, head_gap: int):
        shape = self.rng.choice(PATTERNS)
        for _ in range(30):
            c, r = self.rng.randrange(COLS), self.rng.randrange(ROWS)
            cells = [((c + dc) % COLS, (r + dr) % ROWS) for dc, dr in shape]
            if all(self.wrap_dist(q, self.snake[0]) >= head_gap and all(self.wrap_dist(q, o) >= 2 for o in self.snake) for q in cells):
                for x, y in cells:
                    self.next[x][y] = 1
                return

    def tick(self, k: float):
        for c in range(COLS):
            for r in range(ROWS):
                self.age[c][r] = (min(3, self.age[c][r] + 1) if self.alive[c][r] else 0) if self.next[c][r] else 0
        self.alive = self.next
        for c, r in self.snake:  # the snake keeps the days it covers empty
            self.alive[c][r] = 0
        self.next = life(self.alive)
        for c, r in self.snake:
            self.next[c][r] = 0
        self.drop_in -= 1
        if self.drop_in <= 0 or sum(map(sum, self.alive)) < 14 + k * 30:
            for _ in range(1 + int(k * 2.5)):
                self.drop(6 if k < 0.3 else 4)
            self.drop_in = max(1, round(4 - k * 3))

    def blocked(self, c, r):
        return self.alive[c][r] or self.next[c][r]

    def turn(self):
        """Pick the direction with the longest safe path and the most open space."""
        body = set(self.snake[:-1])

        def depth(pos, d, n):
            if n == 0:
                return 0
            best = 0
            for nd in NB:
                if nd == (-d[0], -d[1]):
                    continue
                q = ((pos[0] + nd[0]) % COLS, (pos[1] + nd[1]) % ROWS)
                if self.blocked(*q) or q in body:
                    continue
                best = max(best, 1 + depth(q, nd, n - 1))
                if best == n:
                    break
            return best

        def area(pos):
            seen, q = {pos}, [pos]
            while q and len(seen) < 40:
                a, b = q.pop(0)
                for dc, dr in NB:
                    n = ((a + dc) % COLS, (b + dr) % ROWS)
                    if n not in seen and not self.blocked(*n) and n not in body:
                        seen.add(n)
                        q.append(n)
            return len(seen)

        best, best_s = self.dir, -1e9
        h = self.snake[0]
        for nd in NB:
            if nd == (-self.dir[0], -self.dir[1]):
                continue
            q = ((h[0] + nd[0]) % COLS, (h[1] + nd[1]) % ROWS)
            if self.alive[q[0]][q[1]] or q in body:
                continue
            sc = (-50 if self.next[q[0]][q[1]] else 0) + depth(q, nd, 6) * 10 + area(q) + (1 if nd == self.dir else 0)
            if sc > best_s:
                best, best_s = nd, sc
        self.dir = best

    def slither(self) -> bool:
        self.turn()
        h = self.snake[0]
        q = ((h[0] + self.dir[0]) % COLS, (h[1] + self.dir[1]) % ROWS)
        if self.alive[q[0]][q[1]]:
            return False
        self.snake.pop()
        if q in self.snake:
            return False
        self.snake.insert(0, q)
        return True

    def frame(self):
        colors = [[GREENS[min(3, 1 + self.age[c][r])] if self.alive[c][r] else GREY for r in range(ROWS)] for c in range(COLS)]
        warn = [[bool(self.next[c][r] and not self.alive[c][r]) for r in range(ROWS)] for c in range(COLS)]
        return colors, warn, list(self.snake)


def record_day():
    moves = int(DAY_END / MOVE)
    for seed in range(1, 400):
        sim = SnakeSim(seed)
        frames, ok = [sim.frame()], True
        for j in range(1, moves + 1):
            k = 0.25 + 0.65 * j / moves  # a busy slice of the day, so the demo has something to dodge
            if not sim.slither():
                ok = False
                break
            if j % 2 == 0:
                sim.tick(k)
            frames.append(sim.frame())
        turns = sum(1 for a, b in zip(frames, frames[1:]) if (b[2][0][1] != a[2][0][1]))
        if ok and turns >= 6:
            return frames
    raise RuntimeError("no surviving demo day found")


def game() -> str:
    """Self-playing demo of TOUCH THE GRASS, simulated with the game's own rules."""
    pct = lambda t: f"{t / LOOP * 100:.2f}%"  # noqa: E731
    frames = record_day()
    css = f"""
.end{{opacity:0;animation:end {LOOP}s steps(1) infinite}}
@keyframes end{{0%{{opacity:0}}{pct(DAY_END)}{{opacity:1}}{pct(LOOP - 0.05)}{{opacity:0}}}}
.blink{{animation:blink 1.1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.fast{{animation:blink .25s steps(1) infinite}}
.bar{{transform-box:fill-box;transform-origin:left center;animation:bar {LOOP}s linear infinite}}
@keyframes bar{{0%{{transform:scaleX(0)}}{pct(DAY_END)}{{transform:scaleX(1)}}100%{{transform:scaleX(1)}}}}
.ck{{opacity:0;animation-duration:{LOOP}s;animation-iteration-count:infinite;animation-timing-function:steps(1)}}
.ring{{animation:ring .8s ease-in-out infinite alternate}}
@keyframes ring{{to{{opacity:.35}}}}
"""
    b = [f'<rect width="{GW}" height="{GH}" fill="#0b0716"/>',
         f'<rect x="{GX - 52}" y="{GY - 34}" width="{COLS * STEP + 70}" height="{ROWS * STEP + 70}" rx="8" fill="#120b24" stroke="#2c1c52" stroke-width="2"/>']
    for c in range(0, COLS, 3):
        b.append(f'<text x="{GX + c * STEP}" y="{GY - 12}" fill="#7d6fae" font-size="11">{MONTHS[(c // 3) % 12]}</text>')
    for r, d in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        b.append(f'<text x="{GX - 44}" y="{GY + r * STEP + 15}" fill="#7d6fae" font-size="11">{d}</text>')

    # every cell animates through the colours the simulation gave it, tick by tick
    for c in range(COLS):
        for r in range(ROWS):
            seq = [f[0][c][r] for f in frames]
            warn = [f[1][c][r] for f in frames]
            x, y = GX + c * STEP, GY + r * STEP
            if len(set(seq)) == 1:
                b.append(f'<rect x="{x}" y="{y}" width="{CS}" height="{CS}" rx="4" fill="{seq[0]}"/>')
            else:
                kf, last = [f"0%{{fill:{seq[0]}}}"], seq[0]
                for j, col in enumerate(seq[1:], 1):
                    if col != last:
                        kf.append(f"{pct(j * MOVE)}{{fill:{col}}}")
                        last = col
                kf.append(f"{pct(LOOP - 0.05)}{{fill:{seq[0]}}}")
                css += f".c{c}_{r}{{animation:c{c}_{r} {LOOP}s steps(1) infinite}}@keyframes c{c}_{r}{{{''.join(kf)}}}"
                b.append(f'<rect class="c{c}_{r}" x="{x}" y="{y}" width="{CS}" height="{CS}" rx="4" fill="{seq[0]}"/>')
            if any(warn):
                kf, last = [f"0%{{opacity:{int(warn[0])}}}"], warn[0]
                for j, w in enumerate(warn[1:], 1):
                    if w != last:
                        kf.append(f"{pct(j * MOVE)}{{opacity:{int(w)}}}")
                        last = w
                kf.append(f"{pct(LOOP - 0.05)}{{opacity:{int(warn[0])}}}")
                css += f".w{c}_{r}{{animation:w{c}_{r} {LOOP}s steps(1) infinite}}@keyframes w{c}_{r}{{{''.join(kf)}}}"
                b.append(f'<g class="w{c}_{r}"><rect class="fast" x="{x - 2}" y="{y - 2}" width="{CS + 4}" height="{CS + 4}" rx="5" fill="none" stroke="#39d353" stroke-width="2"/></g>')

    # the snake of empty days, moving cell by cell like the original
    n_seg = len(frames[0][2])
    for i in range(n_seg - 1, -1, -1):
        c0, r0 = frames[0][2][i]
        kf = []
        for j, f in enumerate(frames):
            c, r = f[2][i]
            kf.append(f"{pct(j * MOVE)}{{transform:translate({(c - c0) * STEP}px,{(r - r0) * STEP}px)}}")
        kf.append(f"{pct(LOOP - 0.05)}{{transform:translate({(frames[-1][2][i][0] - c0) * STEP}px,{(frames[-1][2][i][1] - r0) * STEP}px)}}100%{{transform:translate(0,0)}}")
        css += f".s{i}{{animation:s{i} {LOOP}s steps(1) infinite}}@keyframes s{i}{{{''.join(kf)}}}"
        x, y = GX + c0 * STEP, GY + r0 * STEP
        shrink = 0 if i == 0 else min(3, i * 0.6)
        col = "#a59cc8" if i == 0 else ("#7b72a3" if i % 2 else "#6e6596")
        seg = f'<rect x="{x + shrink:.1f}" y="{y + shrink:.1f}" width="{CS - shrink * 2:.1f}" height="{CS - shrink * 2:.1f}" rx="4" fill="{col}"/>'
        if i == 0:
            seg += (f'<rect x="{x + 4}" y="{y + 6}" width="4" height="6" fill="#efe8ff"/><rect x="{x + 12}" y="{y + 6}" width="4" height="6" fill="#efe8ff"/>'
                    f'<rect x="{x + 6}" y="{y + 8}" width="2" height="3" fill="#0b0716"/><rect x="{x + 14}" y="{y + 8}" width="2" height="3" fill="#0b0716"/>'
                    f'<text x="{x + CS / 2}" y="{y - 8}" fill="#e2d6ff" font-size="10" text-anchor="middle">today</text>')
        b.append(f'<g class="s{i}">{seg}</g>')

    # HUD
    b.append(px.text("TOUCH THE GRASS", 18, 16, 3, INK))
    b.append(f'<text x="20" y="62" fill="#9a8cc4" font-size="12">a tribute to snake. you are a snake of empty days; the graph runs on conway\'s game of life.</text>')
    clocks = ["00:00", "02:00", "04:00", "06:00", "08:00", "10:00", "12:00", "14:00", "16:00", "18:00", "20:00", "22:00", "23:00", "23:59"]
    step = DAY_END / (len(clocks) - 1)
    for i, c in enumerate(clocks):
        start, end = i * step, ((i + 1) * step if i < len(clocks) - 1 else LOOP - 0.05)
        first = 1 if i == 0 else 0
        css += (f".ck{i}{{animation-name:ck{i}}}@keyframes ck{i}{{0%{{opacity:{first}}}"
                f"{pct(start)}{{opacity:1}}{pct(end)}{{opacity:0}}100%{{opacity:{first}}}}}")
        b.append(f'<g class="ck ck{i}">{px.text(c, GW - 18, 14, 4, GOLD if i >= len(clocks) - 2 else "#fff", anchor="end")}</g>')
    b.append(f'<rect x="{GW - 200}" y="50" width="182" height="5" fill="#1a1230"/><rect class="bar" x="{GW - 200}" y="50" width="182" height="5" fill="{LAV}"/>')
    b.append(f'<text x="{GW - 170}" y="{GH - 14}" fill="#7d6fae" font-size="11">Less</text>'
             + "".join(f'<rect x="{GW - 136 + i * 18}" y="{GH - 25}" width="13" height="13" rx="3" fill="{col}"/>' for i, col in enumerate([GREY, *GREENS]))
             + f'<text x="{GW - 44}" y="{GH - 14}" fill="#7d6fae" font-size="11">More</text>')

    b.append(f'<g class="end"><rect width="{GW}" height="{GH}" fill="#0b0716" opacity=".74"/>'
             + px.text("23:59", GW / 2, 84, 3, GOLD, anchor="middle")
             + px.text("YOU TOUCHED GRASS TODAY.", GW / 2, 118, 5, "#39d353", anchor="middle")
             + px.text("0 CONTRIBUTIONS. YOU STAYED GREY ALL DAY.", GW / 2, 172, 2, INK, anchor="middle")
             + f'<g class="blink">{px.text("> CLICK TO PLAY", GW / 2, 216, 2, PINK, anchor="middle")}</g></g>')
    b.append(f'<rect x="2" y="2" width="{GW - 4}" height="{GH - 4}" fill="none" stroke="{EDGE}" stroke-width="4"/>')
    return svg(GW, GH, "".join(b), css, "TOUCH THE GRASS: a snake of empty days dodging a contribution graph that runs on the Game of Life. Click to play.")


# ------------------------------------------------------------- playable page

def play_page() -> str:
    tpl = (ROOT / "scripts" / "play.template.html").read_text(encoding="utf-8")
    data = {"font": px.FONT}
    return tpl.replace("/*SPRITES*/", "const SPR = " + json.dumps(data, separators=(",", ":")) + ";")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for old in ["hero.svg", "stats.svg", "quests.svg", "achievements.svg", "footer.svg", "hero.gif",
                *[f"menu-{m}.svg" for m in ("start", "stats", "skills", "quests", "trophies")]]:
        (OUT / old).unlink(missing_ok=True)
    scenes = {"skills.svg": skills(), "game.svg": game()}
    for name, data in scenes.items():
        (OUT / name).write_text(data, encoding="utf-8")
        print(f"{name:14} {len(data) / 1024:6.1f} KB")
    play = ROOT / "play"
    play.mkdir(exist_ok=True)
    page = play_page()
    (play / "index.html").write_text(page, encoding="utf-8")
    print("play/index.html written")
    # the game also lives in its own public repo, served by GitHub Pages
    game_repo = ROOT.parent / "touch-the-grass"
    if game_repo.is_dir():
        (game_repo / "index.html").write_text(page, encoding="utf-8")
        print("touch-the-grass/index.html written")


if __name__ == "__main__":
    main()
