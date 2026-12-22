"""Globale Einstellungen für KONFISZIERT!"""

TITLE = "KONFISZIERT!"

TILE = 32            # Größe eines Feldes in Pixeln
VIEW_W, VIEW_H = 30, 20
HUD_H = 40           # Statusleiste oben
WIDTH = TILE * VIEW_W
HEIGHT = TILE * VIEW_H + HUD_H
FPS = 60

PLAYER_SPEED = 150   # Pixel pro Sekunde

# Ingame-Uhr (in Minuten seit Mitternacht)
PROLOG_CLOCK = 13 * 60 + 5
SECTION1_CLOCK = 13 * 60 + 30
SECTION2_CLOCK = 15 * 60
DEATH_PENALTY = 10
DEADLINE = 23 * 60 + 59

BOTTLES_TOTAL = 8
BOTTLE_VALUE = 25    # Cent
CAKE_PRICE = 200     # Cent
KEYS_IN_SECTION = 2

# Farben
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
TEXT = (240, 240, 245)
MUTED = (170, 175, 190)
YELLOW = (255, 214, 90)
RED = (230, 70, 70)
GREEN = (110, 210, 120)
BLUE = (110, 170, 255)
PANEL = (22, 26, 44)

LEO_BODY = (60, 110, 200)
LEO_HAIR = (110, 70, 40)
SKIN = (240, 200, 170)
