#this is the roguelike part, the upgrades, states, random events etc
import random

SECTORNAMES = [
    "Boot Sector",
    "Cache Layer",
    "Bus Corridor",
    "Kernel Vault",
    "Firewall Gate",
    "Core Matrix",
    "Singularity",
]

SECTORCHALLENGES = 3

MODIFIERS = {
    "NOMINAL": {
        "label": "NOMINAL",
        "description": "Standard timing and scoring",
        "timemultiplier": 1.0,
        "scoremultiplier": 1.0,
    },
    "DRAIN": {
        "label": "DRAIN",
        "description": "-20% time, +35% score",
        "timemultiplier": 0.8,
        "scoremultiplier": 1.35,
    },
}

RUNUPGRADES = {
    "time": {"name": "Clock Boost", "cost": 180, "description": "+1.5s challenge limit"},
    "memory": {"name": "Buffer Ram", "cost": 170, "description": "+0.6s memorize time"},
    "score": {"name": "Signal Amp", "cost": 200, "description": "+25% score gain"},
    "life": {"name": "Backup Core", "cost": 300, "description": "gain a extra chance"}
}

PERMANENTSHOP = [
    {"key": "permanenttime", "name": "Overclocked RTC", "basecost": 500, "step": 350, "description": "+0.5 base time"},
    {"key": "permanentmemory", "name": "Cold Cache", "basecost": 550, "step": 400, "description": "+0.25s memory time"},
    {"key": "permanentscore", "name": "Root Multiplier", "basecost": 650, "step": 500, "description": "+10% score gain"},
]

BOSSES = [
    {"name": "WATCHDOG.EXE", "challenges": 4, "line": "Overclock Active | No breaks"},
    {"name": "DEFENDER | FIREWALL", "challenges": 5, "line": "Overclock Active | No breaks"},
]

FINALBOSSES = [
    {"name": "CORE OVERRIDE", "challenges": 6, "line": "Overclock Active | No breaks"},
    {"name": "THE WARDEN", "challenges": 7, "line": "Overclock Active | No breaks", "requiresoverclock": True},
]

EVENTS = [
    {"id": "BLIND SIGHT", "kind": "bad", "title": "BLIND SIGHT", "text": "Timer hidden and drains 15% faster this sector"},
    {"id": "SCANNED", "kind": "bad", "title": "SCANNED", "text": "Accuracy requirement jumps to 95% this sector"},
    {"id": "CRACKDOWN", "kind": "bad", "title": "CRACKDOWN", "text": "Add 1 to 3 extra challenges to this sector"},
    {"id": "HIDDEN", "kind": "good", "title": "HIDDEN", "text": "Accuracy requirement drops to 70% this sector"},
    {"id": "SHORTCUT", "kind": "good", "title": "SHORTCUT", "text": "Drop 1 to 3 challenges from this sector"},
    {"id": "BYPASS", "kind": "good", "title": "BYPASS", "text": "Rare skip: jump straight past this sector (not on bosses)"},
]

#helper functions
def sector_name(Sector):
    return SECTORNAMES[(Sector - 1) % len(SECTORNAMES)]


def pick_modifier(Sector):
    if Sector == 1:
        return "NOMINAL"
    return random.choice(["NOMINAL", "DRAIN"])


def pick_challenges(ChallengeNames, Count):
    Plan = []
    while len(Plan) < Count:
        Bag = list(range(len(ChallengeNames)))
        random.shuffle(Bag)
        Plan += Bag
    return Plan[:Count]


def build_sector_plan(ChallengeNames, Extra=0):
    return pick_challenges(ChallengeNames, max(1, SECTORCHALLENGES + Extra))


def make_boss_queue(ChallengeNames, Bosses):
    Queue = []

    for Boss in Bosses:
        Queue.append({
            "name": Boss["name"],
            "line": Boss["line"],
            "plan": pick_challenges(ChallengeNames, Boss["challenges"]),
            "step": 0,
            "requiresoverclock": True,
            "nonstop": True,
        })

    return Queue


def clear_sector_effects(RunState):
    RunState["event"] = None
    RunState["hide_timer"] = False
    RunState["timer_drain"] = 1.0
    RunState["acc_req"] = 0.85


def start_boss_fight(RunState, ChallengeNames, Bosses, IsFinal=False):
    clear_sector_effects(RunState)
    RunState["mode"] = "BOSS"
    RunState["final_boss"] = IsFinal
    RunState["boss_queue"] = make_boss_queue(ChallengeNames, Bosses)
    RunState["boss_index"] = 0
    RunState["overclock"] = True


def apply_event(RunState, ChallengeNames, Event):
    clear_sector_effects(RunState)

    Event = dict(Event)
    RunState["event"] = Event
    Sector = RunState["sector"]

    if Event["id"] == "BLIND SIGHT":
        RunState["hide_timer"] = True
        RunState["timer_drain"] = 1.15

    elif Event["id"] == "SCANNED":
        RunState["acc_req"] = 0.95

    elif Event["id"] == "CRACKDOWN":
        Extra = random.randint(1, 3)
        Event["text"] = f"Add {Extra} extra challenges to this sector."
        RunState["event"] = Event
        RunState["plan"][Sector] = build_sector_plan(ChallengeNames, Extra)

    elif Event["id"] == "HIDDEN":
        RunState["acc_req"] = 0.70

    elif Event["id"] == "SHORTCUT":
        Cut = random.randint(1, 2)
        Event["text"] = f"Drop {Cut} challenges from this sector."
        RunState["event"] = Event
        RunState["plan"][Sector] = build_sector_plan(ChallengeNames, -Cut)

    elif Event["id"] == "BYPASS" and RunState["mode"] != "BOSS":
        return finish_sector(RunState, ChallengeNames, skipped=True)

    return "APPLIED"
BADCHANCE = 0.75
BYPASSCHANCE = 0.02

def trigger_event(RunState, ChallengeNames):
    Roll = random.random()
    if Roll < BADCHANCE:
        Pool = [E for E in EVENTS if E["kind"] == "bad"]
    elif Roll < BADCHANCE + BYPASSCHANCE and RunState["mode"] != "BOSS":
        Pool = [E for E in EVENTS if E["id"] == "BYPASS"]
    else:
        Pool = [E for E in EVENTS if E["kind"] == "good" and E["id"] != "BYPASS"]
        
    Event = random.choice(Pool)
    Status = apply_event(RunState, ChallengeNames, Event)
    return Status, RunState["event"]


def new_run_state(ChallengeNames, Endless=False):
    Sector = 1

    return {
        "mode": "SECTOR",
        "sector": Sector,
        "step": 0,
        "score": 0,
        "lives": 3,
        "combo": 0,
        "best_combo": 0,
        "overclock": False,
        "endless": Endless,
        "final_boss": False,
        "boss_cycle": 0,
        "boss_queue": [],
        "boss_index": 0,
        "mod": pick_modifier(Sector),
        "upgrades": {"time": 0, "memory": 0, "score": 0, "life": 0},
        "plan": {Sector: build_sector_plan(ChallengeNames)},
        "event": None,
        "hide_timer": False,
        "timer_drain": 1.0,
        "acc_req": 0.85,
    }


def roll_upgrade_choices(Count=4):
    Choices = list(RUNUPGRADES)
    random.shuffle(Choices)
    return Choices[:Count]


def buy_run_upgrade(RunState, Key):
    if Key not in RUNUPGRADES:
        return False

    Cost = RUNUPGRADES[Key]["cost"] + RunState["upgrades"][Key] * 90

    if RunState["score"] < Cost:
        return False

    RunState["score"] -= Cost
    RunState["upgrades"][Key] += 1
    if Key == "life":
        RunState["lives"] += 1
    return True


def perm_cost(Item, Save):
    Level = Save.get(Item["key"], 0)
    return Item["basecost"] + Level * Item["step"]


def buy_perm_upgrade(Item, Save):
    Cost = perm_cost(Item, Save)

    if Save.get("bank", 0) < Cost:
        return False

    Save["bank"] -= Cost
    Save[Item["key"]] = Save.get(Item["key"], 0) + 1
    return True


def finish_sector(RunState, ChallengeNames, skipped=False):
    Sector = RunState["sector"]

    if Sector >= len(SECTORNAMES) and not RunState["endless"]:
        start_boss_fight(RunState, ChallengeNames, FINALBOSSES, True)
        return "FINAL_BOSS"

    if Sector in (2, 4) or (RunState["endless"] and Sector % 3 == 0):
        Boss = BOSSES[RunState["boss_cycle"] % len(BOSSES)]
        RunState["boss_cycle"] += 1
        start_boss_fight(RunState, ChallengeNames, [Boss])
        return "BOSS"

    NextSector = Sector + 1

    RunState["sector"] = NextSector
    RunState["step"] = 0
    RunState["mod"] = pick_modifier(NextSector)
    RunState["plan"][NextSector] = build_sector_plan(ChallengeNames)

    clear_sector_effects(RunState)

    if not skipped and NextSector % 2 == 0:
        Status, Event = trigger_event(RunState, ChallengeNames)
        if Status != "APPLIED":
            return Status
        return "EVENT"

    return "SHOP"


def advance_run(RunState, ChallengeNames, Passed):
    if Passed:
        RunState["combo"] += 1
        RunState["best_combo"] = max(RunState["combo"], RunState["best_combo"])
    else:
        RunState["combo"] = 0
        RunState["lives"] -= 1

    if RunState["lives"] <= 0:
        return "GAME_OVER"
    if not Passed:
        return "Retry"

    if RunState["mode"] == "BOSS":
        Boss = RunState["boss_queue"][RunState["boss_index"]]
        Boss["step"] += 1

        if Boss["step"] < len(Boss["plan"]):
            return "BOSS_NEXT"

        RunState["boss_index"] += 1

        if RunState["boss_index"] < len(RunState["boss_queue"]):
            return "BOSS_NEXT"

        WasFinal = RunState["final_boss"]

        RunState["mode"] = "SECTOR"
        RunState["boss_queue"] = []
        RunState["boss_index"] = 0
        RunState["final_boss"] = False
        RunState["overclock"] = False

        if WasFinal and not RunState["endless"]:
            return "VICTORY"

        NextSector = RunState["sector"] + 1
        RunState["sector"] = NextSector
        RunState["step"] = 0
        RunState["mod"] = pick_modifier(NextSector)
        RunState["plan"][NextSector] = build_sector_plan(ChallengeNames)

        clear_sector_effects(RunState)
        return "SHOP"

    RunState["step"] += 1
    Plan = RunState["plan"][RunState["sector"]]

    if RunState["step"] >= len(Plan):
        return finish_sector(RunState, ChallengeNames)

    return "NEXT"
