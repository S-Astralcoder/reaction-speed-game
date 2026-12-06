"""
Generate detailed 128x64 monochrome PROGMEM bitmaps for the ESP32 Reaction Speed Game.
Outputs: src/bitmap.h
"""

from pathlib import Path

W, H = 128, 64


class Canvas:
    def __init__(self, w=W, h=H):
        self.w = w
        self.h = h
        self.px = [[0] * w for _ in range(h)]

    def set(self, x, y, v=1):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = 1 if v else 0

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return 0

    def hline(self, x1, x2, y, v=1):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, v)

    def vline(self, x, y1, y2, v=1):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, v)

    def rect(self, x, y, w, h, v=1):
        self.hline(x, x + w - 1, y, v)
        self.hline(x, x + w - 1, y + h - 1, v)
        self.vline(x, y, y + h - 1, v)
        self.vline(x + w - 1, y, y + h - 1, v)

    def fill_rect(self, x, y, w, h, v=1):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, v)

    def line(self, x0, y0, x1, y1, v=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, v)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, v=1):
        x, y, err = r, 0, 1 - r
        while x >= y:
            for px, py in [
                (cx + x, cy + y), (cx + y, cy + x),
                (cx - y, cy + x), (cx - x, cy + y),
                (cx - x, cy - y), (cx - y, cy - x),
                (cx + y, cy - x), (cx + x, cy - y),
            ]:
                self.set(px, py, v)
            y += 1
            if err < 0:
                err += 2 * y + 1
            else:
                x -= 1
                err += 2 * (y - x + 1)

    def fill_circle(self, cx, cy, r, v=1):
        for y in range(-r, r + 1):
            for x in range(-r, r + 1):
                if x * x + y * y <= r * r:
                    self.set(cx + x, cy + y, v)

    def blit_ascii(self, x, y, art, on="#", off=".", transparent=" "):
        for dy, row in enumerate(art):
            for dx, ch in enumerate(row):
                if ch == on:
                    self.set(x + dx, y + dy, 1)
                elif ch == off:
                    self.set(x + dx, y + dy, 0)

    def to_c_array(self, name):
        assert self.w % 8 == 0
        bytes_per_row = self.w // 8
        out = [f"const unsigned char {name}[] PROGMEM = {{"]
        for y in range(self.h):
            row_bytes = []
            for bx in range(bytes_per_row):
                val = 0
                for bit in range(8):
                    if self.px[y][bx * 8 + bit]:
                        val |= (1 << (7 - bit))
                row_bytes.append(f"0x{val:02X}")
            comma = "," if y < self.h - 1 else ""
            out.append("    " + ", ".join(row_bytes) + comma)
        out.append("};")
        return "\n".join(out)

    def preview(self):
        # Compact half-block preview
        lines = []
        for y in range(0, self.h, 2):
            row = []
            for x in range(self.w):
                top = self.px[y][x]
                bot = self.px[y + 1][x] if y + 1 < self.h else 0
                if top and bot:
                    row.append("█")
                elif top:
                    row.append("▀")
                elif bot:
                    row.append("▄")
                else:
                    row.append(" ")
            lines.append("".join(row))
        return "\n".join(lines)


def draw_beveled_frame(c, x=0, y=0, w=128, h=64):
    # Outer beveled border
    c.hline(x + 2, x + w - 3, y)
    c.hline(x + 2, x + w - 3, y + h - 1)
    c.vline(x, y + 2, y + h - 3)
    c.vline(x + w - 1, y + 2, y + h - 3)
    # Corners
    c.set(x + 1, y + 1)
    c.set(x + w - 2, y + 1)
    c.set(x + 1, y + h - 2)
    c.set(x + w - 2, y + h - 2)
    # Inner subtle frame
    c.hline(x + 4, x + w - 5, y + 2)
    c.hline(x + 4, x + w - 5, y + h - 3)
    c.vline(x + 2, y + 4, y + h - 5)
    c.vline(x + w - 3, y + 4, y + h - 5)
    # Corner rivets
    for rx, ry in [(x + 4, y + 4), (x + w - 5, y + 4), (x + 4, y + h - 5), (x + w - 5, y + h - 5)]:
        c.set(rx, ry)


def draw_stopwatch(c, cx, cy):
    # Crown & pushers
    c.fill_rect(cx - 3, cy - 16, 7, 3, 1)
    c.vline(cx, cy - 13, cy - 11, 1)
    c.vline(cx - 1, cy - 13, cy - 11, 1)
    c.vline(cx + 1, cy - 13, cy - 11, 1)
    # Side angled pusher
    c.line(cx + 8, cy - 11, cx + 11, cy - 14, 1)
    c.line(cx + 9, cy - 10, cx + 12, cy - 13, 1)
    # Outer double ring
    c.circle(cx, cy, 12, 1)
    c.circle(cx, cy, 11, 1)
    c.circle(cx, cy, 9, 1)
    # Dial ticks (12, 3, 6, 9 + diagonals)
    c.vline(cx, cy - 8, cy - 6, 1)
    c.vline(cx, cy + 6, cy + 8, 1)
    c.hline(cx - 8, cx - 6, cy, 1)
    c.hline(cx + 6, cx + 8, cy, 1)
    c.set(cx + 5, cy - 5, 1)
    c.set(cx - 5, cy - 5, 1)
    c.set(cx + 5, cy + 5, 1)
    c.set(cx - 5, cy + 5, 1)
    # Center hub & hand pointing to ~1 o'clock
    c.fill_circle(cx, cy, 2, 1)
    c.line(cx, cy, cx + 5, cy - 5, 1)
    c.line(cx, cy, cx - 3, cy - 2, 1)


def draw_lightning(c, cx, cy, scale=1):
    bolt_big = [
        "      ######  ",
        "     ######   ",
        "    ######    ",
        "   ######     ",
        "  ######      ",
        " ###########  ",
        "############  ",
        "     ######   ",
        "    ######    ",
        "   ######     ",
        "  #####       ",
        " ####         ",
        "###           ",
        "##            ",
    ]
    bolt_small = [
        "   ### ",
        "  ###  ",
        " ##### ",
        "  ###  ",
        " ###   ",
        "##     ",
    ]
    art = bolt_big if scale > 1 else bolt_small
    h = len(art)
    w = len(art[0])
    c.blit_ascii(cx - w // 2, cy - h // 2, art)


def make_welcome():
    c = Canvas()
    draw_beveled_frame(c)

    # Top header band (y=4..15)
    c.fill_rect(6, 4, 116, 12, 1)
    # Chamfer header corners
    c.set(6, 4, 0); c.set(121, 4, 0)
    c.set(6, 15, 0); c.set(121, 15, 0)
    # Little lightning bolts flanking header
    bolt_inv = [
        "..##.",
        ".##..",
        "####.",
        "..##.",
        ".##..",
        "#....",
    ]
    c.blit_ascii(11, 7, bolt_inv, on=".", off="#")
    c.blit_ascii(112, 7, bolt_inv, on=".", off="#")

    # Centerpiece: Stopwatch on left (x=28, y=34) with speed lines
    draw_stopwatch(c, 28, 34)
    # Speed streaks to the left of stopwatch
    c.hline(7, 13, 28, 1)
    c.hline(9, 14, 32, 1)
    c.hline(6, 13, 36, 1)
    c.hline(10, 14, 40, 1)

    # Decorative divider & badge frame on right for title/subtitle
    c.rect(47, 19, 73, 28, 1)
    # Corner accents on right card
    c.fill_rect(47, 19, 3, 3, 1)
    c.fill_rect(117, 19, 3, 3, 1)
    c.fill_rect(47, 44, 3, 3, 1)
    c.fill_rect(117, 44, 3, 3, 1)

    # Bottom pill bar for "PRESS TO START"
    c.hline(10, 117, 50, 1)
    c.hline(10, 117, 59, 1)
    c.vline(9, 51, 58, 1)
    c.vline(118, 51, 58, 1)
    # Small play triangle on left of pill
    play_tri = [
        "#   ",
        "##  ",
        "### ",
        "####",
        "### ",
        "##  ",
        "#   ",
    ]
    c.blit_ascii(14, 51, play_tri)
    return c


def make_get_ready():
    c = Canvas()
    draw_beveled_frame(c)

    # Corner targeting reticles
    c.hline(8, 18, 8); c.vline(8, 8, 15)
    c.hline(109, 119, 8); c.vline(119, 8, 15)
    c.hline(8, 18, 55); c.vline(8, 48, 55)
    c.hline(109, 119, 55); c.vline(119, 48, 55)

    # Detailed Target / Focus Eye-Crosshair on left (cx=28, cy=32)
    cx, cy = 28, 32
    c.circle(cx, cy, 14, 1)
    c.circle(cx, cy, 9, 1)
    c.fill_circle(cx, cy, 3, 1)
    # Crosshair ticks
    c.vline(cx, cy - 17, cy - 11, 1)
    c.vline(cx, cy + 11, cy + 17, 1)
    c.hline(cx - 17, cx - 11, cy, 1)
    c.hline(cx + 11, cx + 17, cy, 1)
    # Diagonal focus pips
    for dx, dy in [(-11, -11), (11, -11), (-11, 11), (11, 11)]:
        c.set(cx + dx, cy + dy, 1)
        c.set(cx + dx + (1 if dx < 0 else -1), cy + dy, 1)

    # Right side status panel
    c.hline(50, 116, 17, 1)
    c.hline(50, 116, 46, 1)
    # Dotted progress / tension bar at bottom right
    for x in range(52, 115, 4):
        c.fill_rect(x, 49, 2, 2, 1)
    return c


def make_go():
    c = Canvas()
    # High-energy starburst / speed-ray border!
    c.rect(0, 0, 128, 64, 1)
    c.rect(2, 2, 124, 60, 1)

    # Diagonal flash rays from corners
    for i in range(0, 16, 4):
        c.line(4 + i, 4, 14 + i, 12)
        c.line(123 - i, 4, 113 - i, 12)
        c.line(4 + i, 59, 14 + i, 51)
        c.line(123 - i, 59, 113 - i, 51)

    # Radiating horizontal action spikes
    for y in [18, 25, 32, 39, 46]:
        c.hline(5, 16 if y == 32 else 11, y)
        c.hline(111 if y == 32 else 116, 122, y)

    # Large central lightning bolt on left-center (cx=32, cy=32)
    draw_lightning(c, 32, 32, scale=2)

    # Bold framed "GO!" box on right
    c.fill_rect(50, 16, 62, 32, 1)
    c.fill_rect(52, 18, 58, 28, 0)
    c.rect(54, 20, 54, 24, 1)
    return c


def make_too_early():
    c = Canvas()
    # Hazard caution stripes along top and bottom (4px tall)
    for x in range(0, 128, 8):
        for dy in range(4):
            c.hline(x + dy, x + dy + 3, dy, 1)
            c.hline(x + dy, x + dy + 3, 60 + dy, 1)
    c.vline(0, 4, 59, 1)
    c.vline(127, 4, 59, 1)
    c.hline(0, 127, 5, 1)
    c.hline(0, 127, 58, 1)

    # Detailed Warning Shield with '!' on left (cx=26, cy=32)
    shield = [
        "       ###       ",
        "      #####      ",
        "     #######     ",
        "    ###...###    ",
        "   ###.....###   ",
        "   ##..###..##   ",
        "  ###..###..###  ",
        "  ##...###...##  ",
        " ###...###...### ",
        " ##....###....## ",
        "###.....#.....###",
        "##.............##",
        "##.....###.....##",
        "##.....###.....##",
        "#################",
        " ############### ",
    ]
    c.blit_ascii(17, 23, shield)

    # Right side message frame
    c.rect(44, 13, 76, 38, 1)
    c.hline(46, 117, 31, 1)
    return c


def make_score_frame():
    c = Canvas()
    draw_beveled_frame(c)

    # Top ornate banner (y=4..14)
    c.fill_rect(22, 4, 84, 11, 1)
    c.set(22, 4, 0); c.set(105, 4, 0)
    c.set(22, 14, 0); c.set(105, 14, 0)

    # Left & Right Laurel / Star ornaments in header
    star = [
        "  #  ",
        "  #  ",
        "#####",
        " ### ",
        " # # ",
    ]
    c.blit_ascii(11, 7, star)
    c.blit_ascii(112, 7, star)

    # Detailed Pixel-Art Trophy Cup on left panel (x=8..35, y=20..54)
    trophy = [
        "  ################  ",
        " ################## ",
        "## ############## ##",
        "## ############## ##",
        "##  ############  ##",
        " ## ############ ## ",
        "  ################  ",
        "   ##############   ",
        "    ############    ",
        "     ##########     ",
        "       ######       ",
        "        ####        ",
        "        ####        ",
        "       ######       ",
        "     ##########     ",
        "    ############    ",
        "   ##############   ",
    ]
    c.blit_ascii(10, 22, trophy)
    # Sparkles around trophy
    c.set(8, 20); c.set(32, 20)
    c.set(6, 32); c.set(34, 30)
    # Pedestal label under trophy
    c.hline(9, 30, 42, 1)
    c.hline(9, 30, 54, 1)
    c.vline(9, 42, 54, 1)
    c.vline(30, 42, 54, 1)

    # Right side: Two stacked metric cards for AVG and TOP
    # Card 1: CURRENT AVG (y=18..36)
    c.rect(36, 18, 84, 18, 1)
    c.fill_rect(36, 18, 26, 18, 1)  # Inverted label tag "AVG"
    # Small clock icon inside/next to AVG or crown in TOP
    # Card 2: TOP BEST (y=39..57)
    c.rect(36, 39, 84, 18, 1)
    c.fill_rect(36, 39, 26, 18, 1)  # Inverted label tag "TOP"

    return c


def main():
    bitmaps = [
        ("BMP_WELCOME", make_welcome()),
        ("BMP_GET_READY", make_get_ready()),
        ("BMP_GO", make_go()),
        ("BMP_TOO_EARLY", make_too_early()),
        ("BMP_SCORE_FRAME", make_score_frame()),
    ]

    header_lines = [
        "#pragma once",
        "#include <pgmspace.h>",
        "",
        "// 128x64 monochrome bitmaps for Adafruit_SSD1306 (row-major, MSB first)",
        "",
    ]

    for name, canvas in bitmaps:
        print(f"=== {name} ===")
        print(canvas.preview())
        print()
        header_lines.append(canvas.to_c_array(name))
        header_lines.append("")

    out_path = Path("src/bitmap.h")
    out_path.write_text("\n".join(header_lines), encoding="utf-8")
    print(f"Wrote {out_path} ({len(bitmaps)} bitmaps)")


if __name__ == "__main__":
    main()
