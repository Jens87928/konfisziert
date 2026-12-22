"""Erkundung: Karten, Figuren, Bewegung, Kollision, Minimap."""
import math

import pygame

import sprites
import ui
from settings import *

# Zeichen in den Karten, die man nicht betreten kann
SOLID = set("HWDMKPCXF#GUBTS=crh")


class Map:
    def __init__(self, name, rows, title="", outdoor=True):
        self.name = name
        self.title = title
        self.rows = [list(r) for r in rows]
        self.h = len(rows)
        self.w = len(rows[0])
        self.outdoor = outdoor
        self.entities = []
        assert all(len(r) == self.w for r in rows), f"Karte {name}: Zeilen unterschiedlich lang"

    def tile(self, tx, ty):
        if 0 <= tx < self.w and 0 <= ty < self.h:
            return self.rows[ty][tx]
        return "#"

    @property
    def offset(self):
        ox = (WIDTH - self.w * TILE) // 2
        oy = HUD_H + (VIEW_H * TILE - self.h * TILE) // 2
        return ox, oy


class Entity:
    """Alles auf der Karte außer Leo: Personen, Gegner, Gegenstände."""

    def __init__(self, eid, kind, tx, ty, name="", sprite=None,
                 solid=True, patrol=None, speed=55, item=None, guard=None, battle=None,
                 active=True, shape="person", facing=(0, 1), drop=None):
        self.id = eid
        self.kind = kind            # "npc", "enemy", "pickup"
        self.x = float(tx * TILE)
        self.y = float(ty * TILE)
        self.name = name
        self.sprite = sprite
        self.anim = 0.0
        self.solid = solid
        self.patrol = patrol        # Liste von Feldern [(tx, ty), ...]
        self.wp = 0
        self.speed = speed
        self.item = item
        self.guard = guard          # id des Gegners, der diesen Gegenstand bewacht
        self.battle = battle        # Liste von Gegner-ids
        self.active = active
        self.shape = shape
        self.facing = facing
        self.drop = drop

    @property
    def rect(self):
        if self.kind == "pickup":
            return pygame.Rect(self.x + 8, self.y + 8, TILE - 16, TILE - 16)
        return pygame.Rect(self.x + 4, self.y + 4, TILE - 8, TILE - 8)

    def show(self):
        self.active = True

    def hide(self):
        self.active = False

    def update(self, dt):
        if not self.patrol or not self.active:
            return
        tx, ty = self.patrol[self.wp]
        gx, gy = tx * TILE, ty * TILE
        dx, dy = gx - self.x, gy - self.y
        dist = math.hypot(dx, dy)
        step = self.speed * dt
        self.anim += dt
        if dist <= step:
            self.x, self.y = gx, gy
            self.wp = (self.wp + 1) % len(self.patrol)
        else:
            self.x += dx / dist * step
            self.y += dy / dist * step
            if abs(dx) > abs(dy):
                self.facing = (1 if dx > 0 else -1, 0)
            else:
                self.facing = (0, 1 if dy > 0 else -1)

    def draw(self, surf, ox, oy, t):
        x = int(self.x + ox)
        y = int(self.y + oy)
        if self.kind == "pickup":
            img = sprites.item(self.item, 2)
            bob = int(math.sin(t * 4 + self.x) * 2)
            surf.blit(shadow(18), (x + 7, y + 25))
            surf.blit(img, (x + (TILE - img.get_width()) // 2, y + (TILE - img.get_height()) // 2 + bob - 2))
            return
        if self.shape == "swarm":
            for i, (dx, dy, name) in enumerate([(-6, 8, "kid1"), (14, 9, "kid2"), (4, -2, "kid3")]):
                frame = sprites.walk_frame(t * 0.8 + i * 0.4)
                face = ("down", "left", "right")[int(t * 0.7 + i) % 3]
                surf.blit(shadow(12), (x + dx + 2, y + dy + 13))
                surf.blit(sprites.char(name, face, frame, 1), (x + dx + 2, y + dy))
        elif self.shape == "pigeon":
            surf.blit(sprites.pigeon(2), (x, y + 2))
        else:
            frame = sprites.walk_frame(self.anim) if self.patrol else 0
            surf.blit(shadow(22), (x + 5, y + 26))
            surf.blit(sprites.char(self.sprite, sprites.facing_name(self.facing), frame, 2), (x, y - 2))
        if self.kind == "enemy":
            # kleines rotes Ausrufezeichen über Gegnern
            bob = int(math.sin(t * 6) * 2)
            pygame.draw.rect(surf, OUTLINE_UI, (x + 13, y - 15 + bob, 6, 13))
            pygame.draw.rect(surf, RED, (x + 14, y - 14 + bob, 4, 7))
            pygame.draw.rect(surf, RED, (x + 14, y - 5 + bob, 4, 2))


_shadows = {}
OUTLINE_UI = (40, 30, 45)


def shadow(w):
    s = _shadows.get(w)
    if s is None:
        s = pygame.Surface((w, max(4, w // 3)), pygame.SRCALPHA)
        pygame.draw.ellipse(s, (0, 0, 0, 70), s.get_rect())
        _shadows[w] = s
    return s


class Player:
    def __init__(self):
        self.x = 0.0
        self.y = 0.0
        self.facing = (0, -1)
        self.walk = 0.0

    @property
    def rect(self):
        return pygame.Rect(int(self.x) + 6, int(self.y) + 8, TILE - 12, TILE - 10)

    @property
    def center(self):
        return self.rect.center

    def tile(self):
        cx, cy = self.center
        return cx // TILE, cy // TILE


class World:
    def __init__(self, game, level):
        self.game = game
        self.level = level
        self.map = None
        self.player = Player()
        self.t = 0.0
        self.invuln = 0.0
        self.safe_pos = None     # letzte Position ohne Gegnerkontakt (für Flucht)
        self.last_tile = None
        self.show_minimap = True

    # ------------------------------------------------------------ Ort
    def place(self, map_name, tx, ty, facing=(0, 1)):
        self.map = self.level.maps[map_name]
        self.player.x = tx * TILE
        self.player.y = ty * TILE
        self.player.facing = facing
        self.last_tile = (tx, ty)
        self.safe_pos = (self.player.x, self.player.y)

    # ------------------------------------------------------------ Kollision
    def hits(self, rect):
        out = []
        for ty in range(rect.top // TILE, (rect.bottom - 1) // TILE + 1):
            for tx in range(rect.left // TILE, (rect.right - 1) // TILE + 1):
                ch = self.map.tile(tx, ty)
                if ch in SOLID:
                    out.append((ch, tx, ty))
        for e in self.map.entities:
            if e.active and e.solid and e.kind != "enemy" and e.rect.colliderect(rect):
                out.append(("entity", e, None))
        return out

    def move(self, dx, dy):
        p = self.player
        bumps = []
        for ax, ay in ((dx, 0), (0, dy)):
            if ax == 0 and ay == 0:
                continue
            old = (p.x, p.y)
            p.x += ax
            p.y += ay
            h = self.hits(p.rect)
            if h:
                p.x, p.y = old
                bumps.extend(h)
        return bumps

    # ------------------------------------------------------------ Update
    def update(self, dt, keys):
        self.t += dt
        self.invuln = max(0.0, self.invuln - dt)
        p = self.player
        dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
        if dx or dy:
            if dx and not dy:
                p.facing = (dx, 0)
            elif dy and not dx:
                p.facing = (0, dy)
            elif dx and dy:
                p.facing = (dx, 0) if p.facing[1] == 0 else (0, dy)
            n = math.hypot(dx, dy)
            step = PLAYER_SPEED * dt
            bumps = self.move(dx / n * step, dy / n * step)
            p.walk += dt
            for b in bumps:
                if b[0] != "entity":
                    self.level.on_bump(b[0], b[1], b[2])
                    if self.game.busy():
                        return
        else:
            p.walk = 0.0

        for e in self.map.entities:
            e.update(dt)

        # Feld-Auslöser (Türen)
        tile = p.tile()
        if tile != self.last_tile:
            self.last_tile = tile
            self.level.on_enter(self.map.tile(*tile), *tile)
            if self.game.busy():
                return

        # Gegenstände und Gegner berühren
        pr = p.rect
        contact = False
        for e in list(self.map.entities):
            if not e.active or not e.rect.colliderect(pr):
                continue
            guarded = e.kind == "pickup" and e.guard and self.level.ent(e.guard).active
            if e.kind == "enemy" or guarded:
                contact = True
                if self.invuln > 0:
                    continue
            if e.kind == "pickup":
                self.level.on_pickup(e)
            elif e.kind == "enemy":
                self.level.on_enemy(e)
            if self.game.busy():
                return
        if not contact:
            self.safe_pos = (p.x, p.y)

    def retreat(self):
        """Nach erfolgreicher Flucht: zurück auf die letzte sichere Position."""
        if self.safe_pos:
            self.player.x, self.player.y = self.safe_pos
            self.last_tile = self.player.tile()
        self.invuln = 1.5

    def interact(self):
        p = self.player
        fx, fy = p.facing
        front = p.rect.move(fx * 18, fy * 18)
        for e in self.map.entities:
            if e.active and e.kind in ("npc", "enemy") and e.rect.colliderect(front):
                self.level.on_interact_entity(e)
                return
        cx, cy = p.center
        tx, ty = (cx + fx * 26) // TILE, (cy + fy * 26) // TILE
        self.level.on_interact_tile(self.map.tile(tx, ty), tx, ty)

    # ------------------------------------------------------------ Zeichnen
    def draw(self, surf):
        surf.fill((15, 15, 22))
        ox, oy = self.map.offset
        m = self.map
        for ty in range(m.h):
            for tx in range(m.w):
                self.level.draw_tile(surf, m, m.rows[ty][tx], tx, ty, ox + tx * TILE, oy + ty * TILE, self.t)
        self.level.draw_overlays(surf, m, ox, oy, self.t)

        drawables = [(e.y, e) for e in m.entities if e.active]
        drawables.append((self.player.y, None))
        drawables.sort(key=lambda d: d[0])
        for _, e in drawables:
            if e is None:
                self.draw_player(surf, ox, oy)
            else:
                e.draw(surf, ox, oy, self.t)

        if m.title and m.name != "vorhof":
            ui.text(surf, m.title, (WIDTH // 2, oy - 26), 30, WHITE, center=True)
        if self.show_minimap and m.name == "vorhof":
            self.draw_minimap(surf)

    def draw_player(self, surf, ox, oy):
        p = self.player
        if self.invuln > 0 and int(self.t * 12) % 2 == 0:
            return
        frame = sprites.walk_frame(p.walk) if p.walk > 0 else 0
        x, y = int(p.x + ox), int(p.y + oy)
        surf.blit(shadow(22), (x + 5, y + 26))
        surf.blit(sprites.char("leo", sprites.facing_name(p.facing), frame, 2), (x, y - 2))

    def draw_minimap(self, surf):
        m = self.map
        s = 4
        w, h = m.w * s, m.h * s
        x0, y0 = WIDTH - w - 12, HUD_H + 10
        ui.panel(surf, (x0 - 6, y0 - 6, w + 12, h + 12), fill=(10, 10, 16), alpha=200, radius=4)
        st = self.game.state
        for ty in range(m.h):
            for tx in range(m.w):
                col = self.level.minimap_color(m.rows[ty][tx])
                if col:
                    pygame.draw.rect(surf, col, (x0 + tx * s, y0 + ty * s, s, s))
        for e in m.entities:
            if not e.active:
                continue
            col = None
            if e.kind == "pickup" and e.item == "bottle" and st.has("quest"):
                col = YELLOW
            elif e.kind == "npc" and e.id == "schmalz":
                col = (255, 120, 190)
            if col:
                pygame.draw.rect(surf, col, (x0 + int(e.x / TILE * s), y0 + int(e.y / TILE * s), s, s))
        if int(self.t * 3) % 2 == 0:
            px, py = self.player.tile()
            pygame.draw.rect(surf, WHITE, (x0 + px * s - 1, y0 + py * s - 1, s + 2, s + 2))
