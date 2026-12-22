"""Speichert alle Grafiken des Spiels als PNG-Vorlagen in den Ordner grafik_vorlagen/.

Starten mit:  python vorlagen_exportieren.py
Die Bilder dort kann man in einem Malprogramm (z. B. Piskel, Aseprite, Paint.NET)
bearbeiten und dann in den Ordner assets/ kopieren. Siehe GRAFIK_ANLEITUNG.txt.
"""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.chdir(os.path.dirname(os.path.abspath(__file__)))

import pygame  # noqa: E402

import sprites  # noqa: E402

pygame.init()
pygame.display.set_mode((1, 1))
sprites.export_all("grafik_vorlagen")
print("Fertig: Vorlagen liegen in", os.path.abspath("grafik_vorlagen"))
