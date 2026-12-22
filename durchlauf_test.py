"""Automatischer Durchlauf vom Titel bis zum Ende von Abschnitt 1. Speichert Screenshots in werkzeuge/screenshots/.

Starten: python werkzeuge/durchlauf_test.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, ROOT); os.chdir(ROOT)
import random, collections
import pygame
pygame.init()
from settings import *
from game import Game
SHOT=os.path.join(HERE,"screenshots")+os.sep
os.makedirs(SHOT, exist_ok=True)
screen=pygame.display.set_mode((WIDTH,HEIGHT))
g=Game(screen)
def key(k):
    g.handle(pygame.event.Event(pygame.KEYDOWN,key=k))
def frame(n=1):
    for _ in range(n):
        g.update(1/60); g.draw()
def shot(name): g.draw(); pygame.image.save(screen, SHOT+name+".png")
class Keys(collections.defaultdict):
    pass
def walk(dirkey, seconds):
    ks=collections.defaultdict(bool); ks[dirkey]=True
    for _ in range(int(seconds*60)):
        if g.busy(): return
        g.world.update(1/60, ks)
log=[]
def resolve(strategy=None, maxsteps=3000):
    """click through dialogs/battles until free"""
    for _ in range(maxsteps):
        frame()
        if g.mode!="play": return
        if g.dialog.active:
            log.append(("D",g.dialog.cur)); key(pygame.K_RETURN); key(pygame.K_RETURN); continue
        if g.battle:
            b=g.battle
            if b.pending and b.pending[0]=="msg":
                log.append(("B",b.pending[1])); key(pygame.K_RETURN); continue
            if b.pending and b.pending[0]=="choose":
                mid=(strategy or default_strategy)(b)
                if mid[0]=="item": b.submit(mid)
                else:
                    alive=b.alive_enemies(); b.submit(("move",mid[1],b.enemies.index(alive[0])))
                continue
        if not g.busy(): return
    raise RuntimeError("stuck")
def default_strategy(b):
    L=b.leo; e=b.alive_enemies()[0]
    if L.hp<25 and g.state.items.get("pausenbrot",0)>0: return ("item","pausenbrot")
    if any(x.charging for x in b.enemies) and "mitleidsblick" in L.moves and not e.has_buff("atk",True): return ("move","mitleidsblick")
    if not e.has_buff("df",True) and e.hp>20: return ("move","augenrollen")
    return ("move","diskutieren")

shot("01_title")
key(pygame.K_RETURN)
frame(5); 
for _ in range(4): frame(30); key(pygame.K_RETURN)
shot("02_prolog_dialog")
# continue until battle choose
for _ in range(200):
    frame()
    if g.battle and g.battle.pending[0]=="choose": break
    key(pygame.K_RETURN)
shot("03_prolog_battle_menu")
resolve()
print("after prolog clock", g.state.clock, g.state.moves, g.state.hp)
shot("04_world")
w=g.world; L=g.level
# talk to schmalz
w.place("vorhof",25,10,(1,0)); w.interact(); 
frame(10); shot("05_schmalz_dialog"); resolve()
print("quest", g.state.has("quest"), L.objective())
# deposit without bottles
w.place("vorhof",6,5,(-1,0)); w.interact(); resolve()
# collect bottles by teleporting onto them
for e in list(w.map.entities):
    if e.kind=="pickup" and e.item=="bottle" and e.active:
        w.place("vorhof", int(e.x//TILE), int(e.y//TILE)); frame(); g.world.update(1/60, collections.defaultdict(bool)); resolve()
print("bottles", g.state.bottles_found, g.state.bottles, "hp", g.state.hp)
shot("06_world_after")
# visit kiosk door
w.place("vorhof",1,9,(0,-1)); walk(pygame.K_UP,1.0); resolve()
print("map now", w.map.name); shot("07_kiosklager")
for e in list(w.map.entities):
    if e.kind=="pickup" and e.active:
        w.place(w.map.name,int(e.x//TILE),int(e.y//TILE)); g.world.update(1/60, collections.defaultdict(bool)); resolve()
        if e.active: w.place(w.map.name,int(e.x//TILE),int(e.y//TILE)); g.world.update(1/60, collections.defaultdict(bool)); resolve()
w.place("kiosklager",5,6,(0,1)); walk(pygame.K_DOWN,1.0); resolve(); print("back at", w.map.name, w.player.tile())
# shed
w.place("vorhof",7,15,(-1,0)); walk(pygame.K_LEFT,1.0); resolve(); print("map now", w.map.name)
for e in list(w.map.entities):
    for _ in range(2):
        if e.kind=="pickup" and e.active:
            w.place(w.map.name,int(e.x//TILE),int(e.y//TILE)); g.world.update(1/60, collections.defaultdict(bool)); resolve()
w.place("schuppen",5,6,(0,1)); walk(pygame.K_DOWN,1.0); resolve(); print("back at", w.map.name, w.player.tile())
print("keys", g.state.keys, "items", g.state.items, "hp", g.state.hp, "clock", g.state.clock, "deaths", g.state.deaths)
# deposit
w.place("vorhof",6,5,(-1,0)); w.interact(); resolve(); print("money", g.state.money)
# boss
g.state.hp=g.state.max_hp
w.place("vorhof",25,10,(1,0)); w.interact()
for _ in range(400):
    frame(); 
    if g.battle and g.battle.pending and g.battle.pending[0]=="choose": break
    key(pygame.K_RETURN)
shot("08_boss")
resolve()
print("after boss: open", g.state.has("mensa_open"), "lvl", g.state.level, "deaths", g.state.deaths, "money", g.state.money)
w.place("vorhof",26,10,(1,0)); walk(pygame.K_RIGHT,0.5); resolve()
print("mode", g.mode); shot("09_end")
# battle log sample
for l in log:
    if l[0]=="B": pass
print(len(log),"log lines")
print("\n".join(str(x) for x in log[:12]))
