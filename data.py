"""Spieldaten: Moves, Items und Gegner.

Neue Abschnitte ergänzt man vor allem hier (Gegner/Moves) und in einer
eigenen Abschnitts-Datei wie vorhof.py (Karte, Figuren, Dialoge).
"""

STAT_NAMES = {"atk": "ATK", "df": "DEF", "spd": "SPD"}

# --------------------------------------------------------------- Leos Moves
MOVES = {
    "diskutieren": {
        "name": "Diskutieren", "power": 10, "strong": ["lehrkraft"],
        "desc": "Normaler Schaden. Stark gegen Lehrkräfte und Referendare.",
    },
    "schlagfertigkeit": {
        "name": "Schlagfertigkeit", "power": 8, "strong": ["schueler", "eltern"], "weak": ["lehrkraft"],
        "desc": "Schaden. Stark gegen Schüler und Eltern, schwach gegen Lehrkräfte.",
    },
    "augenrollen": {
        "name": "Augenrollen", "effect": ("df", 0.6, 3),
        "desc": "Senkt die DEF des Gegners für 3 Runden.",
    },
    "mitleidsblick": {
        "name": "Mitleidsblick", "effect": ("atk", 0.6, 2),
        "desc": "Senkt die ATK des Gegners für 2 Runden.",
    },
    "sprint": {
        "name": "Sprint", "flee": 0.75, "self": True,
        "desc": "Hohe Fluchtchance (nicht gegen Bosse). SPD + für 3 Runden.",
    },
}

# --------------------------------------------------------------- Items
ITEMS = {
    "pausenbrot": {"name": "Pausenbrot", "heal": 20, "desc": "Heilt 20 HP."},
    "energydrink": {"name": "Energydrink", "effect": ("spd", 1.5, 3), "desc": "SPD + für 3 Runden."},
}

# --------------------------------------------------------------- Gegner-Moves
ENEMY_MOVES = {
    "rempeln": {"name": "Rempeln", "power": 5},
    "warum": {"name": "„Warum? Warum? Warum?“", "status": "confused", "turns": 2,
              "text": "Leo ist verwirrt!"},
    "hupen": {"name": "Hupen", "power": 8},
    "jacke": {"name": "„Hast du deine Jacke?“", "effect": ("df", 0.7, 3)},
    "kelle": {"name": "„Kelle hoch!“", "status": "skip", "turns": 1,
              "text": "Leo bleibt brav stehen und muss eine Runde aussetzen."},
    "pfiff": {"name": "Trillerpfeife", "power": 6, "weight": 2},
    "pausenaufsicht": {"name": "Pausenaufsicht", "self_effect": ("df", 1.5, 2)},
    "ermahnung": {"name": "Ermahnung", "power": 6},
    "konfiszieren": {"name": "Konfiszieren", "special": "konfiszieren"},
    "rundmail": {"name": "„Rundmail an alle Eltern“", "effect": ("atk", 0.8, 3)},
    "suv": {"name": "SUV-Rückwärtsgang", "power": 20, "charge": True,
            "warn": "PIEP. PIEP. PIEP. Frau Schmalz-Hübner legt den Rückwärtsgang ein …\n"
                    "(Tipp: Ein „Mitleidsblick“ schwächt den Aufprall.)"},
    "direktorin": {"name": "„Das kläre ich mit der Direktorin“", "heal": 15},
    "kuchen": {"name": "Kuchen umdekorieren",
               "flavor": "Frau Schmalz-Hübner rückt die Kuchenstücke gerade. Es passiert nichts."},
}

# --------------------------------------------------------------- Gegner
ENEMIES = {
    "fuenftklaessler": dict(
        name="Fünftklässler", hp=25, atk=4, df=5, spd=8, moves=["rempeln", "warum"], tags=["schueler"],
        sprite="kid", scale=4),
    "heli_vater": dict(
        name="Helikopter-Vater", hp=35, atk=6, df=7, spd=9, moves=["hupen", "jacke"], tags=["eltern"],
        flee_after=3, flee_text="Der Helikopter-Vater muss dringend sein Kind suchen und rennt davon!",
        sprite="vater"),
    "ben": dict(
        name="Schülerlotse Ben", hp=30, atk=5, df=6, spd=11, moves=["kelle", "pfiff"], tags=["schueler"],
        sprite="ben", scale=5),
    "schmalisch": dict(
        name="Frau Schmalisch", hp=200, atk=8, df=12, spd=6, moves=["pausenaufsicht", "ermahnung"],
        tags=["lehrkraft"], hp_floor=0.9, script={4: "konfiszieren"}, boss=True,
        sprite="schmalisch"),
    "schmalz_huebner": dict(
        name="Frau Schmalz-Hübner", hp=100, atk=8, df=8, spd=7, moves=["rundmail", "suv", "direktorin"], tags=["eltern"],
        leave_at=0.3, heals=2, ai="schmalz", boss=True,
        sprite="schmalz",
        leave_text=[
            "Ein Handy klingelt. Frau Schmalz-Hübner: „Ja? … WAS? Der Elternabend ist HEUTE? … Ich komme!“",
            "Sie springt in ihren SUV und braust davon. Der Bienenstich bleibt auf dem Tisch zurück.",
        ]),
}

# Tutorial-Texte für den Einführungskampf im Prolog
PROLOG_TUTORIAL = {
    1: ["Kämpfe laufen in Runden. Wer mehr SPD hat, ist zuerst dran.\n"
        "Wähle mit den Pfeiltasten, bestätige mit Enter. Mit Esc gehst du im Menü zurück.",
        "„Diskutieren“ macht Schaden, gegen Lehrkräfte sogar besonders viel."],
    2: ["„Augenrollen“ senkt die DEF des Gegners. Danach tut „Diskutieren“ mehr weh."],
    3: ["Unter „Items“ findest du dein Pausenbrot. Es heilt 20 HP."],
}
