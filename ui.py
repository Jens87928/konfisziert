"""Zeichen-Hilfen: Schrift, Textboxen, Balken, Figuren und Dialoge."""
import pygame
from settings import *

CONFIRM_KEYS = {pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_e}
CANCEL_KEYS = {pygame.K_ESCAPE, pygame.K_BACKSPACE, pygame.K_x}
UP_KEYS = {pygame.K_UP, pygame.K_w}
DOWN_KEYS = {pygame.K_DOWN, pygame.K_s}
LEFT_KEYS = {pygame.K_LEFT, pygame.K_a}
RIGHT_KEYS = {pygame.K_RIGHT, pygame.K_d}

_fonts = {}


def font(size):
    f = _fonts.get(size)
    if f is None:
        f = pygame.font.Font(None, size)
        _fonts[size] = f
    return f


def text(surf, s, pos, size=24, color=TEXT, center=False, right=False, shadow=True):
    f = font(size)
    img = f.render(s, True, color)
    r = img.get_rect()
    if center:
        r.center = pos
    elif right:
        r.topright = pos
    else:
        r.topleft = pos
    if shadow:
        surf.blit(f.render(s, True, BLACK), r.move(1, 1))
    surf.blit(img, r)
    return r


def wrap(s, size, width):
    f = font(size)
    lines = []
    for para in s.split("\n"):
        line = ""
        for word in para.split(" "):
            test = word if not line else line + " " + word
            if f.size(test)[0] <= width:
                line = test
            else:
                if line:
                    lines.append(line)
                line = word
        lines.append(line)
    return lines


def panel(surf, rect, fill=PANEL, border=(220, 220, 235), alpha=235, radius=8):
    rect = pygame.Rect(rect)
    s = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(s, (*fill, alpha), s.get_rect(), border_radius=radius)
    if border:
        pygame.draw.rect(s, border, s.get_rect(), 2, border_radius=radius)
    surf.blit(s, rect.topleft)


def bar(surf, rect, frac, color, back=(50, 50, 62)):
    rect = pygame.Rect(rect)
    pygame.draw.rect(surf, back, rect, border_radius=3)
    frac = max(0.0, min(1.0, frac))
    if frac > 0:
        r = rect.copy()
        r.width = max(1, int(rect.width * frac))
        pygame.draw.rect(surf, color, r, border_radius=3)
    pygame.draw.rect(surf, BLACK, rect, 1, border_radius=3)


def hp_color(frac):
    if frac > 0.5:
        return GREEN
    if frac > 0.25:
        return YELLOW
    return RED


def cursor(surf, x, y, color=YELLOW):
    """Kleines Dreieck als Auswahlpfeil (x, y = Mitte links)."""
    pygame.draw.polygon(surf, color, [(x, y - 7), (x + 10, y), (x, y + 7)])


def money(cents):
    return f"{cents // 100},{cents % 100:02d} €"


def lighter(c, f=1.25):
    return tuple(min(255, int(v * f)) for v in c)


def darker(c, f=0.7):
    return tuple(int(v * f) for v in c)


# ---------------------------------------------------------------- Dialoge
class DialogBox:
    """Textbox unten am Bildschirm mit Schreibmaschinen-Effekt."""

    SIZE = 27
    SPEED = 70  # Zeichen pro Sekunde

    def __init__(self):
        self.queue = []
        self.cur = None
        self.shown = 0.0
        self.lines = []
        self.t = 0.0

    @property
    def active(self):
        return self.cur is not None

    def push(self, speaker, msg):
        self.queue.append((speaker, msg))
        if self.cur is None:
            self._next()

    def clear(self):
        self.queue.clear()
        self.cur = None

    def _next(self):
        self.cur = self.queue.pop(0) if self.queue else None
        self.shown = 0.0
        if self.cur:
            self.lines = wrap(self.cur[1], self.SIZE, WIDTH - 140)

    def _total(self):
        return sum(len(l) for l in self.lines)

    def update(self, dt):
        self.t += dt
        if self.cur:
            self.shown += dt * self.SPEED

    def confirm(self):
        if not self.cur:
            return
        if self.shown < self._total():
            self.shown = self._total()
        else:
            self._next()

    def draw(self, surf):
        if not self.cur:
            return
        speaker, _ = self.cur
        h = 52 + 30 * max(2, len(self.lines))
        rect = pygame.Rect(40, HEIGHT - h - 16, WIDTH - 80, h)
        panel(surf, rect)
        y = rect.y + 14
        if speaker:
            col = YELLOW if speaker in ("SYSTEM", "TUTORIAL") else (255, 170, 120)
            text(surf, speaker, (rect.x + 24, y), 26, col)
            y += 30
        color = TEXT if speaker else (190, 210, 255)
        left = int(self.shown)
        for line in self.lines:
            if left <= 0:
                break
            text(surf, line[:left], (rect.x + 24, y), self.SIZE, color)
            left -= len(line)
            y += 28
        if self.shown >= self._total() and int(self.t * 2.5) % 2 == 0:
            bx, by = rect.right - 30, rect.bottom - 22
            pygame.draw.polygon(surf, YELLOW, [(bx - 7, by - 4), (bx + 7, by - 4), (bx, by + 4)])
