"""KONFISZIERT! – Startdatei.

Starten mit:  python main.py
Fehlt Pygame, wird es beim ersten Start automatisch installiert.
"""
import os
import subprocess
import sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def ensure_pygame():
    try:
        import pygame  # noqa: F401
        return
    except ImportError:
        pass
    print("Pygame fehlt – wird jetzt installiert (einmalig, braucht Internet) …")
    for package in ("pygame-ce", "pygame"):
        cmd = [sys.executable, "-m", "pip", "install", "--user", package]
        if subprocess.call(cmd) == 0:
            try:
                import importlib
                import site
                importlib.invalidate_caches()
                user_site = site.getusersitepackages()
                if user_site not in sys.path:
                    sys.path.append(user_site)
                import pygame  # noqa: F401
                return
            except ImportError:
                continue
    print("\nPygame konnte nicht installiert werden.")
    print("Bitte im Terminal ausführen:  python -m pip install pygame-ce")
    input("Enter zum Beenden …")
    sys.exit(1)


def main():
    ensure_pygame()
    import pygame
    from game import Game
    from settings import FPS, HEIGHT, TITLE, WIDTH

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    game = Game(screen)
    while game.running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        for event in pygame.event.get():
            game.handle(event)
        game.update(dt)
        game.draw()
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
