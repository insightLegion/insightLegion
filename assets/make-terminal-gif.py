"""Draws assets/terminal.gif for the profile README: three typed lines and a tender notice scraped into JSON.
Run: python assets/make-terminal-gif.py  (needs Pillow and DejaVu Sans Mono)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 14)
CW = FONT.getlength('M')
LH = 22
PAD, TOP = 22, 44
BG, BAR, FG, DIM, OK, KEY, HL = '#0d1117', '#161b22', '#e6edf3', '#7d8590', '#3fb950', '#79c0ff', '#1f2a37'

LINES = ['i turn government websites into data.', 'fine-tuned a bengali OCR model for voter rolls.', 'i follow tenders until the pattern shows.']
BOX = [
    '┌─ notice inviting tender ──────────────┐',
    '│ Tender ID      2026_MSC_000417_1      │',
    '│ Organisation   State Medical Services │',
    '│ Estimated cost Rs 1,84,50,000         │',
    '│ Bids received  Four (4)               │',
    '│ Stage          Award of contract      │',
    '└───────────────────────────────────────┘',
]
JSON = ['{', '  "tender_id": "2026_MSC_000417_1",', '  "org": "state-medical-services",', '  "value_inr": 18450000,', '  "bids": 4,', '  "stage": "aoc"', '}']
ARROW = '  scrape ───▶  '
COLS = len(BOX[0]) + len(ARROW) + max(map(len, JSON))
ROWS = 1 + 1 + len(BOX) + 1 + 2
W, H = int(PAD * 2 + COLS * CW) + 8, TOP + ROWS * LH + PAD


def frame(typed, box_rows, json_rows, arrow, scan, cursor_on, cursor_line):
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 30], fill=BAR)
    for i, c in enumerate(('#3d444d',) * 3):
        d.ellipse([14 + i * 20, 10, 26 + i * 20, 22], fill=c)
    d.text((W / 2, 15), 'insightLegion — zsh', font=FONT, fill=DIM, anchor='mm')

    def prompt(row, text, cur):
        y = TOP + row * LH
        d.text((PAD, y), '$', font=FONT, fill=OK)
        d.text((PAD + 2 * CW, y), text, font=FONT, fill=FG)
        if cur and cursor_on:
            x = PAD + (2 + len(text)) * CW
            d.rectangle([x, y + 2, x + CW - 1, y + LH - 4], fill=FG)

    prompt(0, typed[0], cursor_line == 0)
    for r in range(box_rows):
        y = TOP + (2 + r) * LH
        if scan == r:
            d.rectangle([PAD - 4, y - 1, PAD + len(BOX[0]) * CW + 4, y + LH - 5], fill=HL)
        d.text((PAD, y), BOX[r], font=FONT, fill=FG if 0 < r < len(BOX) - 1 else DIM)
    if arrow:
        y = TOP + (2 + 3) * LH
        d.text((PAD + len(BOX[0]) * CW, y), ARROW[:arrow], font=FONT, fill=OK)
    jx = PAD + (len(BOX[0]) + len(ARROW)) * CW
    for r in range(json_rows):
        y = TOP + (2 + r) * LH
        line = JSON[r]
        if ':' in line:
            k, v = line.split(':', 1)
            d.text((jx, y), k + ':', font=FONT, fill=KEY)
            d.text((jx + (len(k) + 1) * CW, y), v, font=FONT, fill=FG)
        else:
            d.text((jx, y), line, font=FONT, fill=DIM)
    base = 2 + len(BOX) + 1
    for i in (1, 2):
        if typed[i] is not None:
            prompt(base + i - 1, typed[i], cursor_line == i)
    return im


frames, times = [], []
def add(im, ms):
    frames.append(im); times.append(ms)

typed = ['', None, None]
for n in range(0, len(LINES[0]) + 1, 2):
    typed[0] = LINES[0][:n]; add(frame(typed, 0, 0, 0, None, True, 0), 45)
typed[0] = LINES[0]
add(frame(typed, 0, 0, 0, None, True, 0), 400)
for r in range(1, len(BOX) + 1):
    add(frame(typed, r, 0, 0, None, False, -1), 70)
for a in range(1, len(ARROW) + 1, 2):
    add(frame(typed, len(BOX), 0, a, None, False, -1), 40)
for r in range(1, len(JSON) + 1):
    add(frame(typed, len(BOX), r, len(ARROW), r - 1 if 0 < r - 1 < len(BOX) - 1 else None, False, -1), 260)
add(frame(typed, len(BOX), len(JSON), len(ARROW), None, False, -1), 700)
for i in (1, 2):
    for n in range(0, len(LINES[i]) + 1, 2):
        typed[i] = LINES[i][:n]; add(frame(typed, len(BOX), len(JSON), len(ARROW), None, True, i), 45)
    typed[i] = LINES[i]
    add(frame(typed, len(BOX), len(JSON), len(ARROW), None, True, i), 500)
for k in range(6):
    add(frame(typed, len(BOX), len(JSON), len(ARROW), None, k % 2 == 0, 2), 500)

# one palette for every frame, taken from a full frame and a scanning frame, so colours never shift
sample = Image.new('RGB', (W, H * 2))
sample.paste(frame(['x' * 40] * 3, len(BOX), len(JSON), len(ARROW), None, True, 2), (0, 0))
sample.paste(frame(['x'] * 3, len(BOX), len(JSON), len(ARROW), 2, True, 0), (0, H))
pal = sample.quantize(colors=64, method=Image.Quantize.MEDIANCUT)
frames = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
out = Path(__file__).with_name('terminal.gif')
frames[0].save(out, save_all=True, append_images=frames[1:], duration=times, loop=0, optimize=True, disposal=1)
print(out, f'{W}x{H}', len(frames), 'frames', out.stat().st_size // 1024, 'KB', sum(times) / 1000, 's')
