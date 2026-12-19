# Pixel sprites for Tiny Pookie. Each string row is one pixel row; see PALETTE for keys.
PALETTE = {
    'o': '#0d1633',  # outline
    'w': '#fbf3e4',  # fur
    's': '#dfe3f2',  # fur shade
    'p': '#f2a6b8',  # inner ear
    'k': '#0d1633',  # eyes
    'n': '#e8798f',  # nose
    'b': '#f6b2a0',  # blush
    'm': '#0d1633',  # mouth
}

# Sitting, eyes closed in a happy ^ ^, paws together in front.
AWAKE = [
    "....oo............oo....",
    "...owwo..........owwo...",
    "...owpwo........owpwo...",
    "..owppwwoooooooowwppwo..",
    "..owwwwwwwwwwwwwwwwwwo..",
    ".owwwwwwwwwwwwwwwwwwwwo.",
    ".owwwwwwwwwwwwwwwwwwwwo.",
    ".owwwwkwwwwwwwwwwkwwwwo.",
    ".owwwkwkwwwwwwwwkwkwwwo.",
    ".owwkwwwkwwwwwwkwwwkwwo.",
    ".owbbwwwwwwnnwwwwwbbwwo.",
    ".owbbwwwwwmwwmwwwwbbwwo.",
    "..owwwwwwwwmmwwwwwwwwo..",
    "...owwwwwwwwwwwwwwwwo...",
    "..owwwwwwwwwwwwwwwwwwo..",
    ".owwwwwwwwwwwwwwwwwwwwo.",
    ".owwwwowwwwwwwwwwowwwwo.",
    ".owwwwowwwwwwwwwwowwwwo.",
    ".owssswwwssssssswwwsssso",
    "..ooooooooooooooooooooo.",
]

# Curled up asleep: head low, eyes shut as short lines.
SLEEP = [
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
    "....oo............oo....",
    "...owwo..........owwo...",
    "..owpwwoooooooooowwpwo..",
    ".owwwwwwwwwwwwwwwwwwwwo.",
    ".owwwwwwwwwwwwwwwwwwwwo.",
    ".owwwwwwwwwwwwwwwwwwwwo.",
    ".owwkkkwwwwwwwwwwkkkwwo.",
    ".owwwwwwwwwnnwwwwwwwwwo.",
    "owwwwwwwwwwwwwwwwwwwwwwo",
    "owwwwwwwwwwwwwwwwwwwwwwo",
    "owwwwwwwwwwwwwwwwwwwwwwo",
    "owwwwwwwwwwwwwwwwwwwwwwo",
    "osssssssssssssssssssssso",
    ".oooooooooooooooooooooo.",
]

# Round glasses with open eyes behind them, drawn over the awake face (lenses cover the ^ ^ eyes).
def _glasses():
    g = [['.'] * 24 for _ in range(12)]
    for lx in (3, 14):
        for x in range(lx, lx + 7):
            g[6][x] = g[11][x] = 'o'
        for y in range(7, 11):
            g[y][lx] = g[y][lx + 6] = 'o'
            for x in range(lx + 1, lx + 6):
                g[y][x] = 'g'
        g[8][lx + 3] = g[9][lx + 3] = 'k'
    for x in (1, 2, 10, 11, 12, 13, 21, 22):
        g[8][x] = 'o'
    return [''.join(r) for r in g]


GLASSES = _glasses()

PALETTE['g'] = '#fffdf8'  # lens


def rects(rows, px, x0=0, y0=0):
    out = []
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            c = row[x]
            if c == '.':
                x += 1
                continue
            run = 1
            while x + run < len(row) and row[x + run] == c:
                run += 1
            out.append((x0 + x * px, y0 + y * px, run * px, px, PALETTE[c]))
            x += run
    return out


