"""Pixel-Art für KONFISZIERT!

Alle Grafiken werden hier im Code als 16×16-Pixel-Art erzeugt und vergrößert
angezeigt. Liegt im Ordner assets/ eine PNG mit passendem Namen, wird
stattdessen diese geladen (siehe GRAFIK_ANLEITUNG.txt):

    assets/figuren/<name>.png   48×64  (3 Laufbilder × 4 Richtungen: unten, links, rechts, oben)
    assets/tiles/<name>.png     16×16  (manche größer, siehe TILE_SIZES)
    assets/items/<name>.png     16×16
"""
import math
import os
import random

import pygame

BASE = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(BASE, "assets")

OUTLINE = (40, 30, 45)


def shade(c, f=0.75):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def tint(c, f=1.2):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def _override(folder, name):
    path = os.path.join(ASSET_DIR, folder, name + ".png")
    if os.path.exists(path):
        try:
            return pygame.image.load(path).convert_alpha()
        except pygame.error:
            return pygame.image.load(path)
    return None


def grid(rows, pal):
    """Wandelt ein Textraster in eine Surface um ('.' = durchsichtig)."""
    w = max(len(r) for r in rows)
    s = pygame.Surface((w, len(rows)), pygame.SRCALPHA)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            col = pal.get(ch)
            if col is not None:
                s.set_at((x, y), col)
    return s


def scaled(surf, factor):
    w, h = surf.get_size()
    return pygame.transform.scale(surf, (int(w * factor), int(h * factor)))


# =========================================================================== Figuren
# Rollen-Zeichen: O Umriss, H/h Haare, S/s Haut, E Augen, T/t Oberteil,
# P/p Hose, B Schuhe, G Brille, C/c Mütze, K dunkles Accessoire, R Reflektor, M Bart
BODY = {
    "down": [
        "................",
        ".....OOOOOO.....",
        "....OHHHHHHO....",
        "...OHHHHHHHHO...",
        "...OHhHHHHhHO...",
        "...OHSSSSSSHO...",
        "...OSSESSESSO...",
        "...OSSSSSSSSO...",
        "....OSSssSSO....",
        "...OTTTTTTTTO...",
        "..OTTTTTTTTTTO..",
        "..OStTTTTTTtSO..",
        "...OTTTTTTTTO...",
    ],
    "up": [
        "................",
        ".....OOOOOO.....",
        "....OHHHHHHO....",
        "...OHHHHHHHHO...",
        "...OHHHHHHHHO...",
        "...OHHHhHHHHO...",
        "...OHHhHHhHHO...",
        "...OHHHHHHHHO...",
        "....OSSSSSSO....",
        "...OTTTTTTTTO...",
        "..OTTTTtTTTTTO..",
        "..OStTTTtTTtSO..",
        "...OTTTTTTTTO...",
    ],
    "side": [
        "................",
        ".....OOOOOO.....",
        "....OHHHHHHO....",
        "...OHHHHHHHHO...",
        "...OHHHHHHHHO...",
        "...OHHHHSSSSO...",
        "...OHHHSSSESO...",
        "...OHHSSSSSSO...",
        "....OHSSSSsO....",
        "....OTTTTTTO....",
        "....OTTTTTTO....",
        "....OTTSStTO....",
        "....OTTTTTTO....",
    ],
}

LEGS = {
    "front": [
        ["....OPPPPPPO....",
         "....OPPOOPPO....",
         "....OBBOOBBO...."],
        ["....OPPPPPPO....",
         "....OPPOOBBO....",
         "....OBBO........"],
        ["....OPPPPPPO....",
         "....OBBOOPPO....",
         "........OBBO...."],
    ],
    "side": [
        [".....OPPPPO.....",
         ".....OPPPPO.....",
         ".....OBBBBBO...."],
        ["....OPPPPPPO....",
         "...OPPO..OPPO...",
         "..OBBO....OBBBO."],
        [".....OPPPPO.....",
         "....OPPOOPPO....",
         "....OBBOOBBBO..."],
    ],
}

# Accessoires: pro Richtung {zeile: muster}; '.' lässt das Pixel unverändert
ACCESSORIES = {
    "glasses": {
        "down": {5: ".....GGGGGG.....", 6: "....GLELLELG...."},
        "side": {5: "........GGGG....", 6: "........GLEL...."},
    },
    "longhair": {
        "down": {5: "...H........H...", 6: "...H........H...", 7: "...H........H...",
                 8: "...HH......HH...", 9: "...OH......HO...", 10: "...OH......HO..."},
        "up": {8: "....HHHHHHHH....", 9: "...OHHHHHHHHO...", 10: "...OHhHHHHhHO...",
               11: "...OHHHHHHHHO..."},
        "side": {8: "...OHH..........", 9: "...OHHO.........", 10: "...OHHO........."},
    },
    "bun": {
        "down": {0: "......OOOO......", 1: ".....OHHHHO....."},
        "up": {0: "......OOOO......", 1: ".....OHhhHO....."},
        "side": {0: "..OOO...........", 1: ".OHHHO..........", 2: ".OHhHOHHHHHO...."},
    },
    "sunglasses": {
        "down": {2: "....OKKHHKKO...."},
        "up": {},
        "side": {2: "....OHHHKKKO...."},
    },
    "mustache": {
        "down": {8: "......MMMM......"},
        "side": {8: ".........MM....."},
    },
    "cap": {
        "down": {1: ".....OOOOOO.....", 2: "....OCCCCCCO....", 3: "...OCCCCCCCCO...",
                 4: "...OccccccccO..."},
        "up": {2: "....OCCCCCCO....", 3: "...OCCCCCCCCO...", 4: "...OCCCCCCCCO..."},
        "side": {2: "....OCCCCCCO....", 3: "...OCCCCCCCCO...", 4: "...OCCCCCCcccccO"},
    },
    "vest": {
        "down": {10: "..O.RRRRRRRR.O..", 12: "...ORRRRRRRRO..."},
        "up": {10: "..O.RRRRRRRR.O..", 12: "...ORRRRRRRRO..."},
        "side": {10: "....ORRRRRRO....", 12: "....ORRRRRRO...."},
    },
    "keycard": {
        "down": {9: ".....K....K.....", 10: "......K..K......", 11: ".......RR......."},
        "side": {9: "........K.......", 10: "........KR......"},
    },
    "hood": {
        "down": {9: "...OTtTTTTtTO..."},
        "up": {8: "....OtTTTTtO....", 9: "...OTtttttTTO..."},
        "side": {8: "....OtSSSSsO....", 9: "....OttTTTTO...."},
    },
}

SKIN_LIGHT = (242, 204, 172)
SKIN_MID = (214, 166, 124)
SKIN_DARK = (150, 100, 70)

CHARACTERS = {
    "leo": dict(hair=(112, 68, 40), skin=SKIN_LIGHT, shirt=(58, 110, 205), pants=(42, 54, 92),
                shoes=(236, 236, 236), acc=["hood"]),
    "schmalisch": dict(hair=(84, 80, 96), skin=SKIN_LIGHT, shirt=(116, 62, 138), pants=(58, 58, 70),
                       shoes=(30, 30, 34), acc=["longhair", "bun", "glasses"]),
    "schmalz": dict(hair=(240, 208, 112), skin=SKIN_MID, shirt=(238, 120, 172), pants=(246, 244, 238),
                    shoes=(200, 60, 110), acc=["longhair", "sunglasses"]),
    "vater": dict(hair=(132, 132, 138), skin=SKIN_LIGHT, shirt=(112, 132, 82), pants=(202, 182, 140),
                  shoes=(92, 62, 42), acc=["mustache"]),
    "ben": dict(hair=(150, 92, 42), skin=SKIN_MID, shirt=(252, 214, 40), pants=(52, 62, 92),
                shoes=(30, 30, 34), acc=["cap", "vest"], cap=(246, 246, 246)),
    "pfeiffer": dict(hair=(60, 55, 50), skin=SKIN_MID, shirt=(40, 48, 66), pants=(36, 40, 52),
                     shoes=(20, 20, 24), acc=["keycard"]),
    "kid1": dict(hair=(92, 60, 30), skin=SKIN_LIGHT, shirt=(242, 150, 60), pants=(60, 80, 140),
                 shoes=(240, 90, 90), acc=[]),
    "kid2": dict(hair=(30, 26, 24), skin=SKIN_DARK, shirt=(90, 190, 220), pants=(80, 60, 50),
                 shoes=(250, 250, 250), acc=[]),
    "kid3": dict(hair=(200, 80, 40), skin=SKIN_LIGHT, shirt=(220, 90, 160), pants=(50, 50, 60),
                 shoes=(120, 200, 90), acc=["longhair"]),
}

DIRS = ["down", "left", "right", "up"]


def _char_palette(c):
    cap = c.get("cap", (240, 240, 240))
    return {
        "O": OUTLINE, "H": c["hair"], "h": shade(c["hair"]), "S": c["skin"], "s": shade(c["skin"], 0.86),
        "E": (34, 26, 40), "T": c["shirt"], "t": shade(c["shirt"]), "P": c["pants"], "p": shade(c["pants"]),
        "B": c["shoes"], "G": (28, 28, 36), "C": cap, "c": shade(cap, 0.8), "K": (26, 26, 32),
        "R": (226, 226, 236), "M": shade(c["hair"], 0.6), "L": (206, 226, 240),
    }


def _build_char(name, direction, frame):
    c = CHARACTERS[name]
    key = "side" if direction in ("left", "right") else direction
    rows = [list(r) for r in BODY[key]]
    legs = LEGS["side" if key == "side" else "front"][frame]
    rows += [list(r) for r in legs]
    for acc in c["acc"]:
        for y, pattern in ACCESSORIES[acc].get(key, {}).items():
            for x, ch in enumerate(pattern):
                if ch != ".":
                    rows[y][x] = ch
    surf = grid(["".join(r) for r in rows], _char_palette(c))
    if direction == "left":
        surf = pygame.transform.flip(surf, True, False)
    return surf


def char_sheet(name):
    """48×64-Blatt: Spalten = Laufbilder 0-2, Zeilen = unten, links, rechts, oben."""
    key = ("sheet", name)
    if key in _cache:
        return _cache[key]
    sheet = _override("figuren", name)
    if sheet is None:
        sheet = pygame.Surface((48, 64), pygame.SRCALPHA)
        for row, d in enumerate(DIRS):
            for frame in range(3):
                sheet.blit(_build_char(name, d, frame), (frame * 16, row * 16))
    _cache[key] = sheet
    return sheet


def char(name, direction="down", frame=0, scale=2):
    key = ("char", name, direction, frame, scale)
    s = _cache.get(key)
    if s is None:
        sheet = char_sheet(name)
        fw, fh = sheet.get_width() // 3, sheet.get_height() // 4
        sub = sheet.subsurface((frame * fw, DIRS.index(direction) * fh, fw, fh)).copy()
        s = scaled(sub, scale * 16 / fw)
        _cache[key] = s
    return s


def facing_name(facing):
    return {(0, 1): "down", (0, -1): "up", (1, 0): "right", (-1, 0): "left"}.get(tuple(facing), "down")


def walk_frame(t):
    return (1, 0, 2, 0)[int(t * 8) % 4]


# =========================================================================== Kacheln
_cache = {}


class Canvas:
    """Kleine Malhilfe für 16×16-Kacheln."""

    def __init__(self, w=16, h=16, fill=None):
        self.s = pygame.Surface((w, h), pygame.SRCALPHA)
        if fill:
            self.s.fill(fill)

    def px(self, x, y, c):
        if 0 <= x < self.s.get_width() and 0 <= y < self.s.get_height():
            self.s.set_at((x, y), c)

    def rect(self, x, y, w, h, c):
        pygame.draw.rect(self.s, c, (x, y, w, h))

    def hline(self, x0, x1, y, c):
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x, y0, y1, c):
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def blit(self, other, x=0, y=0):
        self.s.blit(other.s if isinstance(other, Canvas) else other, (x, y))


ASPHALT = (104, 107, 116)
GRASS = (92, 154, 74)
BRICK = (164, 86, 66)
MORTAR = (196, 150, 128)
WOOD = (150, 104, 62)
FLOOR = (164, 122, 82)


def _noise(c, base, variant, n, cols):
    rnd = random.Random(variant * 7919 + n)
    for _ in range(n):
        c.px(rnd.randrange(16), rnd.randrange(16), rnd.choice(cols))


def t_asphalt(v=0):
    c = Canvas(fill=ASPHALT)
    _noise(c, ASPHALT, v, 14, [shade(ASPHALT, 0.88), tint(ASPHALT, 1.1), shade(ASPHALT, 0.93)])
    if v == 3:
        c.hline(2, 5, 11, shade(ASPHALT, 0.8))
        c.px(6, 12, shade(ASPHALT, 0.8))
    return c


def t_grass(v=0):
    c = Canvas(fill=GRASS)
    rnd = random.Random(v * 31 + 5)
    for _ in range(6):
        x, y = rnd.randrange(1, 15), rnd.randrange(2, 15)
        c.px(x, y, shade(GRASS, 0.78))
        c.px(x - 1, y - 1, shade(GRASS, 0.78))
        c.px(x + 1, y - 1, shade(GRASS, 0.78))
    for _ in range(5):
        c.px(rnd.randrange(16), rnd.randrange(16), tint(GRASS, 1.18))
    if v == 3:
        c.px(11, 4, (250, 250, 250))
        c.px(10, 4, (250, 230, 90))
        c.px(12, 4, (250, 250, 250))
        c.px(11, 3, (250, 250, 250))
        c.px(11, 5, (250, 250, 250))
    return c


def t_brick(v=0):
    c = Canvas(fill=MORTAR)
    rnd = random.Random(v * 13 + 1)
    for row in range(4):
        off = 0 if row % 2 == 0 else 4
        for bx in range(-8, 16, 8):
            col = shade(BRICK, rnd.uniform(0.9, 1.08))
            c.rect(bx + off, row * 4, 7, 3, col)
            c.hline(bx + off, bx + off + 6, row * 4, tint(col, 1.1))
    return c


def t_window(v=0):
    c = t_brick(v)
    c.rect(2, 2, 12, 11, (232, 232, 238))
    c.rect(3, 3, 10, 9, (150, 196, 226))
    c.vline(8, 3, 11, (232, 232, 238))
    c.hline(3, 12, 7, (232, 232, 238))
    c.px(4, 4, (220, 240, 255))
    c.px(5, 4, (220, 240, 255))
    c.px(4, 5, (220, 240, 255))
    c.rect(1, 13, 14, 2, (210, 210, 216))
    return c


def t_door_main(v=0):
    c = Canvas(fill=(70, 74, 84))
    c.rect(1, 0, 14, 16, (96, 100, 110))
    c.rect(2, 1, 12, 15, (150, 196, 226))
    c.px(3, 2, (220, 240, 255))
    c.px(4, 2, (220, 240, 255))
    c.px(3, 3, (220, 240, 255))
    hx = 12 if v == 0 else 3
    c.rect(hx, 7, 1, 4, (200, 200, 210))
    if v == 0:
        c.rect(4, 5, 7, 4, (214, 52, 52))      # rotes Schild "geschlossen"
        c.hline(5, 9, 7, (250, 250, 250))
    return c


def t_door_mensa(v=0):
    opened = v == 1
    c = t_brick(2)
    if opened:
        c.rect(1, 1, 14, 15, (30, 28, 34))
        c.rect(2, 12, 12, 4, (50, 56, 60))
        c.rect(3, 13, 10, 1, (110, 210, 120))
    else:
        c.rect(1, 1, 14, 15, OUTLINE)
        c.rect(2, 2, 12, 14, (138, 90, 56))
        for x in (4, 7, 10):
            c.vline(x, 2, 15, shade((138, 90, 56), 0.85))
        c.rect(11, 8, 2, 2, (236, 206, 90))
    return c


def t_fence(v=0, bg="asphalt"):
    c = t_grass(v) if bg == "grass" else t_asphalt(v)
    for x in range(1, 16, 4):
        c.vline(x, 1, 15, (78, 80, 92))
        c.vline(x + 1, 1, 15, (110, 112, 126))
        c.px(x, 0, (78, 80, 92))
    c.hline(0, 15, 3, (90, 92, 104))
    c.hline(0, 15, 12, (90, 92, 104))
    return c


def t_gate(v=0):
    c = t_grass(v)
    for x in range(0, 16, 3):
        c.vline(x, 0, 15, (44, 48, 58))
        c.vline(x + 1, 0, 15, (70, 76, 88))
    c.rect(0, 2, 16, 2, (44, 48, 58))
    c.rect(0, 12, 16, 2, (44, 48, 58))
    return c


def t_kiosk(v=0):
    """v: 0 = Markise, 1 = Theke, 2 = Wand, 3 = Theke mit Schild."""
    c = Canvas(fill=(232, 192, 96))
    if v == 0:
        for x in range(0, 16, 4):
            c.rect(x, 0, 2, 11, (214, 56, 56))
            c.rect(x + 2, 0, 2, 11, (246, 244, 238))
        for x in range(0, 16, 4):
            c.rect(x + 1, 11, 2, 2, (214, 56, 56))
        c.hline(0, 15, 13, shade((232, 192, 96), 0.8))
    elif v in (1, 3):
        c.rect(0, 0, 16, 10, (60, 48, 40))
        for i, col in enumerate([(220, 60, 50), (60, 140, 220), (250, 210, 60), (90, 190, 90)]):
            c.rect(1 + i * 4, 4, 3, 5, col)
            c.hline(1 + i * 4, 3 + i * 4, 4, tint(col, 1.2))
        c.rect(0, 10, 16, 3, (190, 140, 70))
        c.hline(0, 15, 10, (220, 170, 90))
        if v == 3:
            c.rect(2, 0, 12, 3, (40, 40, 48))
            c.hline(4, 11, 1, (250, 210, 60))
    else:
        for x in range(0, 16, 4):
            c.vline(x, 0, 15, shade((232, 192, 96), 0.82))
        c.hline(0, 15, 15, shade((232, 192, 96), 0.7))
    return c


def t_door_small(v=0):
    c = t_asphalt(v)
    c.rect(2, 0, 12, 16, OUTLINE)
    c.rect(3, 1, 10, 15, (124, 82, 48))
    c.vline(8, 1, 15, shade((124, 82, 48), 0.8))
    c.rect(10, 8, 2, 2, (236, 206, 90))
    c.rect(4, 3, 8, 3, (240, 236, 220))         # Schild "Lager"
    c.hline(5, 10, 4, (80, 80, 90))
    return c


def t_pfand(v=0):
    c = t_asphalt(v)
    c.rect(2, 0, 12, 16, OUTLINE)
    c.rect(3, 1, 10, 14, (176, 182, 194))
    c.rect(4, 2, 8, 4, (24, 30, 34))
    c.hline(5, 9, 3, (90, 230, 120))
    c.hline(5, 7, 4, (90, 230, 120))
    c.rect(5, 8, 6, 4, (60, 64, 74))
    c.rect(6, 9, 4, 2, (20, 20, 26))
    c.px(11, 13, (110, 240, 120) if v % 2 == 0 else (40, 110, 50))
    c.hline(3, 12, 15, shade((176, 182, 194), 0.7))
    return c


def t_shed(v=0):
    """v: 0 = Wand, 1 = Dach."""
    if v == 1:
        c = Canvas(fill=(140, 52, 44))
        for y in range(0, 16, 4):
            c.hline(0, 15, y, (110, 38, 34))
            off = 0 if (y // 4) % 2 == 0 else 2
            for x in range(off, 16, 4):
                c.px(x, y + 1, (110, 38, 34))
        return c
    c = Canvas(fill=WOOD)
    for x in range(0, 16, 4):
        c.vline(x, 0, 15, shade(WOOD, 0.7))
        c.px(x + 2, (x * 3) % 16, shade(WOOD, 0.82))
    return c


def t_shed_door(v=0):
    c = Canvas(fill=shade(WOOD, 0.75))
    c.rect(1, 1, 14, 15, shade(WOOD, 0.9))
    for x in (4, 8, 12):
        c.vline(x, 1, 15, shade(WOOD, 0.7))
    for i in range(12):
        c.px(2 + i, 13 - i, shade(WOOD, 0.6))
    c.hline(1, 14, 2, shade(WOOD, 0.6))
    c.hline(1, 14, 13, shade(WOOD, 0.6))
    c.rect(11, 7, 2, 2, (200, 200, 210))
    return c


def t_bikerack(v=0):
    c = t_asphalt(v)
    for x in (1, 6, 11):
        c.vline(x, 5, 14, (170, 174, 186))
        c.vline(x + 3, 5, 14, (170, 174, 186))
        c.hline(x + 1, x + 2, 4, (170, 174, 186))
        c.px(x, 15, (80, 82, 92))
        c.px(x + 3, 15, (80, 82, 92))
    if v == 1:  # ein Fahrrad
        for cx in (4, 11):
            pygame.draw.circle(c.s, (30, 30, 36), (cx, 10), 3, 1)
        c.hline(4, 11, 8, (220, 60, 60))
        c.px(8, 7, (220, 60, 60))
        c.hline(10, 12, 6, (30, 30, 36))
    return c


def t_bin(v=0, bg="asphalt"):
    c = t_grass(v) if bg == "grass" else t_asphalt(v)
    c.rect(4, 4, 8, 11, OUTLINE)
    c.rect(5, 5, 6, 9, (48, 110, 66))
    c.vline(7, 6, 13, (40, 90, 56))
    c.vline(9, 6, 13, (40, 90, 56))
    c.rect(3, 2, 10, 3, OUTLINE)
    c.hline(4, 11, 3, (70, 140, 90))
    c.hline(5, 10, 15, shade(ASPHALT if bg != "grass" else GRASS, 0.7))
    return c


def t_bush(v=0):
    c = t_grass(v)
    dark, mid, light = (40, 96, 48), (58, 128, 60), (96, 170, 84)
    pygame.draw.circle(c.s, OUTLINE, (8, 8), 7)
    pygame.draw.circle(c.s, dark, (8, 8), 6)
    pygame.draw.circle(c.s, mid, (7, 7), 5)
    for x, y in [(5, 5), (6, 4), (9, 6), (4, 8), (10, 9)]:
        c.px(x, y, light)
    if v % 2:
        c.px(10, 5, (220, 60, 70))
        c.px(6, 10, (220, 60, 70))
    return c


def t_table(v=0):
    """v: 0 = Kuchenreste, 1 = mit Bienenstich."""
    c = t_asphalt(v)
    c.rect(1, 3, 14, 10, OUTLINE)
    c.rect(2, 4, 12, 8, (246, 246, 242))
    for x in range(2, 14, 3):
        c.px(x, 11, (226, 120, 150))
    c.rect(3, 5, 4, 3, (150, 96, 60))        # Marmorkuchen-Krümel
    c.px(4, 6, (230, 210, 170))
    if v == 1:
        c.rect(8, 5, 5, 4, (246, 210, 110))   # Bienenstich
        c.hline(8, 12, 5, (200, 150, 60))
        c.hline(8, 12, 8, (230, 180, 90))
    c.vline(2, 13, 15, OUTLINE)
    c.vline(13, 13, 15, OUTLINE)
    return c


def t_busstop_base(v=0):
    return t_asphalt(v)


def t_wall_inside(v=0):
    c = Canvas(fill=(92, 80, 78))
    c.rect(0, 12, 16, 4, (70, 58, 56))
    c.hline(0, 15, 12, (120, 104, 100))
    for x in range(0, 16, 8):
        c.vline(x, 0, 11, (82, 70, 68))
    return c


def t_floor(v=0):
    c = Canvas(fill=FLOOR)
    for y in range(0, 16, 4):
        c.hline(0, 15, y, shade(FLOOR, 0.82))
        off = (y // 4 * 5 + v * 3) % 16
        c.vline(off, y, y + 3, shade(FLOOR, 0.82))
    _noise(c, FLOOR, v, 5, [tint(FLOOR, 1.08), shade(FLOOR, 0.92)])
    return c


def t_carton(v=0):
    c = t_floor(v)
    c.rect(1, 2, 14, 13, OUTLINE)
    c.rect(2, 3, 12, 11, (198, 156, 100))
    c.hline(2, 13, 7, (160, 120, 76))
    c.vline(8, 3, 7, (230, 200, 150))
    c.rect(4, 9, 8, 3, (210, 50, 40))
    c.hline(5, 10, 10, (250, 210, 60))
    return c


def t_tools(v=0):
    c = t_floor(v)
    for i in range(10):
        c.px(3 + i // 2, 1 + i, (130, 92, 50))
        c.px(4 + i // 2, 1 + i, (110, 76, 40))
    c.hline(1, 6, 1, (170, 170, 180))
    for x in range(1, 7, 2):
        c.px(x, 2, (170, 170, 180))
    pygame.draw.circle(c.s, OUTLINE, (11, 11), 4)
    pygame.draw.circle(c.s, (240, 240, 240), (11, 11), 3)
    c.px(11, 11, (30, 30, 30))
    c.px(10, 10, (30, 30, 30))
    return c


def t_exit(v=0):
    c = t_floor(v)
    c.rect(2, 0, 12, 16, (30, 30, 34))
    c.rect(3, 10, 10, 6, (120, 60, 50))
    c.rect(4, 2, 8, 2, (110, 210, 120))       # grünes Notausgang-Licht
    return c


# Große Sprites, die über ihre Kachel hinausragen
def big_tree():
    c = Canvas(24, 30)
    c.rect(10, 18, 4, 11, (104, 70, 40))
    c.vline(10, 18, 28, (84, 56, 32))
    c.rect(8, 28, 8, 2, (70, 110, 60))
    for (x, y, r, col) in [(12, 11, 11, OUTLINE), (12, 11, 10, (40, 104, 50)), (9, 9, 7, (58, 132, 62)),
                           (15, 13, 6, (50, 118, 56)), (8, 7, 3, (100, 176, 88))]:
        pygame.draw.circle(c.s, col, (x, y), r)
    c.px(16, 8, (100, 176, 88))
    c.px(15, 6, (100, 176, 88))
    return c


def big_suv():
    c = Canvas(32, 32)
    body, dark = (34, 36, 44), (20, 20, 26)
    c.rect(2, 1, 28, 30, OUTLINE)
    c.rect(3, 2, 26, 28, body)
    c.rect(5, 5, 22, 7, (120, 166, 196))          # Windschutzscheibe
    c.hline(6, 12, 6, (190, 220, 240))
    c.rect(5, 12, 22, 10, (50, 52, 62))           # Dach
    c.rect(5, 23, 22, 4, (110, 150, 180))         # Heckscheibe
    c.rect(4, 1, 5, 2, (250, 240, 180))           # Scheinwerfer
    c.rect(23, 1, 5, 2, (250, 240, 180))
    c.rect(4, 29, 5, 2, (220, 50, 50))            # Rücklichter
    c.rect(23, 29, 5, 2, (220, 50, 50))
    for y in (6, 22):
        c.rect(0, y, 3, 6, dark)
        c.rect(29, y, 3, 6, dark)
    c.rect(12, 27, 8, 2, (240, 240, 240))         # Nummernschild
    return c


def big_busstop():
    c = Canvas(16, 28)
    c.rect(7, 8, 2, 20, (150, 152, 160))
    pygame.draw.circle(c.s, OUTLINE, (8, 7), 7)
    pygame.draw.circle(c.s, (250, 212, 44), (8, 7), 6)
    pygame.draw.circle(c.s, (40, 140, 70), (8, 7), 6, 1)
    c.vline(6, 4, 10, (40, 140, 70))
    c.vline(10, 4, 10, (40, 140, 70))
    c.hline(6, 10, 7, (40, 140, 70))
    c.rect(4, 16, 8, 5, (240, 240, 240))          # Fahrplan
    c.hline(5, 10, 17, (90, 90, 100))
    c.hline(5, 9, 19, (90, 90, 100))
    return c


TILE_GEN = {
    "asphalt": t_asphalt, "grass": t_grass, "brick": t_brick, "window": t_window,
    "door_main": t_door_main, "door_mensa": t_door_mensa, "fence": t_fence, "fence_grass":
        lambda v=0: t_fence(v, "grass"), "gate": t_gate, "kiosk": t_kiosk, "door_small": t_door_small,
    "pfand": t_pfand, "shed": t_shed, "shed_door": t_shed_door, "bikerack": t_bikerack, "bin": t_bin,
    "bin_grass": lambda v=0: t_bin(v, "grass"), "bush": t_bush, "table": t_table, "wall_inside": t_wall_inside,
    "floor": t_floor, "carton": t_carton, "tools": t_tools, "exit": t_exit,
}
# Kacheln, deren Varianten unterschiedliche Dinge zeigen (werden einzeln exportiert)
TILE_VARIANTS = {"kiosk": 4, "door_main": 2, "door_mensa": 2, "shed": 2, "table": 2, "bikerack": 2, "pfand": 2}
BIG_GEN = {"tree": big_tree, "suv": big_suv, "busstop": big_busstop}


def tile(name, variant=0, scale=2):
    key = ("tile", name, variant, scale)
    s = _cache.get(key)
    if s is None:
        raw = _override("tiles", f"{name}_{variant}") or _override("tiles", name)
        if raw is None:
            if name in BIG_GEN:
                raw = BIG_GEN[name]().s
            else:
                raw = TILE_GEN[name](variant).s
        s = scaled(raw, scale)
        _cache[key] = s
    return s


# =========================================================================== Items & Tiere
ITEM_GRIDS = {
    "bottle": (["......OO........",
                ".....OWWO.......",
                ".....OGGO.......",
                ".....OggO.......",
                "....OGGGGO......",
                "...OGGgGGGO.....",
                "...OGLgGGGO.....",
                "...OGLgGGGO.....",
                "...OWWWWWWO.....",
                "...OWRRRRWO.....",
                "...OGLgGGGO.....",
                "...OGGgGGGO.....",
                "...OGGgGGGO.....",
                "....OOOOOO......"],
               {"O": OUTLINE, "W": (236, 236, 236), "G": (72, 172, 94), "g": (54, 140, 74),
                "L": (170, 236, 180), "R": (214, 60, 60)}),
    "key": (["................",
             "....OOOO........",
             "...OYYYYO.......",
             "..OYYOOYYO......",
             "..OYO..OYOOOOOO.",
             "..OYYOOYYYYYYYYO",
             "...OYYYYOOOOYOYO",
             "....OOOO....O.O.",
             ], {"O": OUTLINE, "Y": (250, 212, 60)}),
    "pausenbrot": (["................",
                    "..OOOOOOOOOOO...",
                    ".OBBBBBBBBBBBO..",
                    ".OBbbbbbbbbbBO..",
                    ".OGGGGGGGGGGGO..",
                    ".OKKKKRKKKKKKO..",
                    ".OBbbbbbbbbbBO..",
                    ".OBBBBBBBBBBBO..",
                    "..OOOOOOOOOOO...",
                    ], {"O": OUTLINE, "B": (214, 164, 92), "b": (238, 208, 150), "G": (110, 190, 80),
                        "K": (250, 220, 120), "R": (220, 70, 60)}),
    "energydrink": (["....OOOOO.......",
                     "...OSSSSSO......",
                     "...OBBBBBO......",
                     "...OBYBBBO......",
                     "...OBBYBBO......",
                     "...OBBBYBO......",
                     "...OBBYBBO......",
                     "...OBYBBBO......",
                     "...OBBBBBO......",
                     "...OSSSSSO......",
                     "....OOOOO......."],
                    {"O": OUTLINE, "S": (200, 204, 214), "B": (44, 92, 222), "Y": (250, 230, 60)}),
}


def item(name, scale=2):
    key = ("item", name, scale)
    s = _cache.get(key)
    if s is None:
        raw = _override("items", name)
        if raw is None:
            rows, pal = ITEM_GRIDS[name]
            raw = grid(rows, pal)
        s = scaled(raw, scale)
        _cache[key] = s
    return s


PIGEON = (["................",
           "................",
           "................",
           "..........OOO...",
           ".........OgggO..",
           ".........OgEgYY.",
           "...OOOOOOOgggO..",
           "..OGGGGGGGGGGO..",
           ".OGGgggGGGGGO...",
           ".OGGGgggGGGGO...",
           "..OGGGGGGGGO....",
           "...OOOWWOOO.....",
           ".....Y..Y.......",
           "................"],
          {"O": OUTLINE, "G": (160, 162, 176), "g": (110, 112, 132), "E": (230, 120, 40),
           "Y": (236, 170, 60), "W": (250, 250, 250)})


def pigeon(scale=2):
    key = ("pigeon", scale)
    if key not in _cache:
        raw = _override("figuren", "taube") or grid(*PIGEON)
        _cache[key] = scaled(raw, scale)
    return _cache[key]


# =========================================================================== Kampfhintergrund
def battle_background(outdoor, w, h):
    key = ("battle_bg", outdoor, w, h)
    if key in _cache:
        return _cache[key]
    lw, lh = w // 2, h // 2
    c = Canvas(lw, lh)
    if outdoor:
        wall_h = 112
        for y in range(0, wall_h, 16):
            for x in range(0, lw, 16):
                name = "window" if (y == 32 and (x // 16) % 3 == 1) else "brick"
                c.blit(tile(name, (x // 16 + y) % 3, 1), x, y)
        c.rect(0, wall_h, lw, 3, (130, 130, 140))
        for y in range(wall_h + 3, lh, 16):
            for x in range(0, lw, 16):
                c.blit(tile("asphalt", (x * 7 + y * 3) % 4, 1), x, y)
    else:
        for y in range(0, 112, 16):
            for x in range(0, lw, 16):
                c.blit(tile("wall_inside", 0, 1), x, y)
        for y in range(112, lh, 16):
            for x in range(0, lw, 16):
                c.blit(tile("floor", (x + y) % 3, 1), x, y)
    surf = scaled(c.s, 2)
    _cache[key] = surf
    return surf


def export_all(folder):
    """Speichert alle erzeugten Grafiken als PNG-Vorlagen (in Originalgröße)."""
    for sub in ("figuren", "tiles", "items"):
        os.makedirs(os.path.join(folder, sub), exist_ok=True)
    for name in CHARACTERS:
        pygame.image.save(char_sheet(name), os.path.join(folder, "figuren", name + ".png"))
    pygame.image.save(grid(*PIGEON), os.path.join(folder, "figuren", "taube.png"))
    for name, fn in TILE_GEN.items():
        if name in TILE_VARIANTS:
            for v in range(TILE_VARIANTS[name]):
                pygame.image.save(fn(v).s, os.path.join(folder, "tiles", f"{name}_{v}.png"))
        else:
            pygame.image.save(fn(0).s, os.path.join(folder, "tiles", name + ".png"))
    for name, fn in BIG_GEN.items():
        pygame.image.save(fn().s, os.path.join(folder, "tiles", name + ".png"))
    for name, (rows, pal) in ITEM_GRIDS.items():
        pygame.image.save(grid(rows, pal), os.path.join(folder, "items", name + ".png"))
