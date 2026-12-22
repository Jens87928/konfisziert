"""Kampf-Simulation fürs Balancing: spielt jeden Kampf tausendfach mit einfachen Strategien.

Starten: python werkzeuge/kampf_simulation.py
Ausgabe pro Kampf: (Ergebnisse, durchschnittliche Runden, durchschnittliche Rest-HP von Leo)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, ROOT); os.chdir(ROOT)
import random, statistics
from game import State
from battle import Battle
class G: pass
def strat_smart(b):
    L=b.leo; e=b.alive_enemies()[0]
    if L.hp<22 and b.game.state.items.get("pausenbrot",0)>0: return ("item","pausenbrot")
    if any(x.charging for x in b.enemies) and not e.has_buff("atk",True): return ("move","mitleidsblick")
    if not e.has_buff("df",True) and e.hp>20: return ("move","augenrollen")
    return ("move","diskutieren")
def strat_naive(b):
    return ("move","diskutieren")
def sim(enemies, hp=60, lvl=1, bread=1, strat=strat_smart, n=2000):
    res={"win":0,"lose":0,"flee":0}; rounds=[]; hpleft=[]
    for _ in range(n):
        g=G(); g.state=State(); g.state.hp=hp; g.state.items["pausenbrot"]=bread
        g.state.moves=["diskutieren","augenrollen","schlagfertigkeit","mitleidsblick","sprint"]
        b=Battle(g,enemies,{})
        while not b.done:
            if b.pending[0]=="choose":
                c=strat(b)
                if c[0]=="move": c=("move",c[1],b.enemies.index(b.alive_enemies()[0]))
                b._advance(c)
            else: b._advance(None)
        res[b.result]+=1; rounds.append(b.round); hpleft.append(b.leo.hp)
    return res, statistics.mean(rounds), statistics.mean(hpleft)
for name,en in [("swarm",["fuenftklaessler"]*3),("vater",["heli_vater"]),("ben",["ben"])]:
    print(name, sim(en), "naive", sim(en,strat=strat_naive))
for hp,bread in [(60,1),(60,3),(45,1),(35,2)]:
    print("boss hp",hp,"bread",bread, sim(["schmalz_huebner"],hp=hp,bread=bread), "naive", sim(["schmalz_huebner"],hp=hp,bread=bread,strat=strat_naive))
