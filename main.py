#this is the main file, that connects everything
import os, json, time, pygame 
import challenges as ch
import theroguelikepart as rl 
import audiographics as ag 
WIDTH = 1000
HEIGHT = 680 
FOLDER = os.path.dirname(os.path.abspath(__file__))
SAVE_PATH = os.path.join(FOLDER, "save.json")
pygame.init()
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("OVERCLOCK")

CLOCK = pygame.time.Clock()
FONTS = ag.make_fonts()
CRT = ag.make_crt(WIDTH, HEIGHT)
ag.make_text_rain(WIDTH, HEIGHT)
ag.init_music(os.path.join(FOLDER, "audio", "music.wav"))
ag.start_music()

GAME = {
    "screen": "MENU",
    "run": None, 
    "challenge": None, 
    "typed": "",
    "result": None ,
    "next": "", 
    "paused": False ,
    "pause_start": 0,
    "running": True 
}

BUTTONS = []
#save handling 
def load_save():
    SAVE = {
        "runs": 0,
        "best": 0,
        "bank": 0,
        "permanenttime": 0,
        "permanentmemory": 0,
        "permanentscore": 0
    }
    try:
        with open(SAVE_PATH) as FILE:
            SAVE.update(json.load(FILE))
    except (OSError, ValueError):
        pass 

def write_save():
    with open(SAVE_PATH, "w") as FILE:
        json.dump(SAVE, FILE)

SAVE = load_save() 

def go(Name):
    GAME["screen"] = Name 

def quit_game(Value):
    GAME["running"] = False 

def new_run(Endless):
    GAME["run"] = rl.new_run_state(ch.CHALLENGE_NAMES, Endless)
    go("INTRO")

def current_name():
    RUN = GAME["run"]
    if RUN["mode"] == "BOSS":
        BOSS = RUN["boss_queue"][RUN["boss_index"]]
        Index = BOSS["plan"][BOSS["step"]]
    else:
        Index = RUN["plan"][RUN["sector"]][RUN["step"]]
    return ch.CHALLENGE_NAMES[Index]

def start_challenge(Overclock):
    RUN = GAME["run"]
    if RUN["mode"] == "BOSS":
        Overclock = True 
    RUN["overclock"] = Overclock
    MOD = rl.MODIFIERS[RUN["mod"]]
    TimeMultiplier = MOD["timemultiplier"] / RUN["timer_drain"]
    GAME["challenge"] = ch.make_challenge(
        current_name(),
        RUN["sector"],
        RUN["mod"],
        RUN["upgrades"],
        SAVE,
        Overclock,
        TimeMultiplier
    )
    GAME["typed"] == ""
    go("PLAY")

def finish_challenge(Result):
    Passed, Accuracy, Elapsed, Info = Result 
    RUN = GAME["run"]
    CHALLENGE = GAME["challenge"]

    Name = CHALLENGE["name"]
    Sector = RUN["sector"]
    Overclock = RUN["overclock"]
    ScoreMultiplier = rl.MODIFIERS[RUN["mod"]]["scoremultiplier"]
    Status = rl.advance_run(RUN, ch.CHALLENGE_NAMES, Passed)
    Points = ch.score_points(
        Passed,
        Accuracy,
        Elapsed,
        CHALLENGE["limit"],
        Name,
        Sector,
        RUN["upgrades"],
        SAVE["permanentscore"],
        ScoreMultiplier,
        Overclock,
        RUN["combo"]
    )
    RUN["score"] += Points
    GAME["result"] = (Passed, Accuracy, Info, Points)
    GAME["next"] = Status 
    go("Result")

def follow(Status):
    if Status == "VICTORY" or Status == "GAME_OVER":
        SAVE["bank"] += GAME["run"]["score"] // 4
        SAVE["runs"] += 1
        SAVE["best"] = max(SAVE["best"], GAME["run"]["score"])
        write_save()
        GAME["next"] = Status
        go("END")
    elif Status == "SHOP":
        go("UPGRADE")
    elif Status == "EVENT":
        go("EVENT") 
    elif Status == "BYPASS":
        go("BYPASS")
    else:
        go("INTRO")

def continue_result(Value):
    follow(GAME["next"])

def use_bypass(Value):
    Status = rl.finish_sector(
        GAME["run"],
        ch.CHALLENGE_NAMES,
        skipped = True 
    )

    follow(Status)

def by_upgrade(Key):
    rl.buy_run_upgrade(GAME["run"], Key)

def buy_permanent(Item):
    if rl.buy_perm_upgrade(Item, SAVE):
        write_save()

def submit():
    RUN = GAME["run"]
    CHALLENGE = GAME["challenge"]
    Result = ch.check_submit(
        CHALLENGE,
        GAME["typed"],
        RUN["sector"],
        RUN["acc_req"]
    )
    WrongLength = False 
    if CHALLENGE["type"] == "CODE":
        Digits = [C for C in GAME["typed"] if C.isdigit()]
        if len(Digits) != CHALLENGE["digits"]:
            WrongLength = True 
    if not WrongLength:
        GAME["typed"] = ""
    if Result is not None:
        finish_challenge(Result)

def word_answer(SaidSeen):
    Hit, Result = ch.check_word(
        GAME["challenge"],
        SaidSeen,
        GAME["run"]["acc_req"]
    )
    if Result is not None:
        finish_challenge(Result)

def toggle_pause():
    GAME["paused"] = not GAME["paused"]
    if GAME["paused"]:
        GAME["pause_start"] = time.perf_counter()
    elif GAME["screen"] == "PLAY":
        PausedTime = time.perf_counter() - GAME["pause_start"]
        GAME["challenge"]["start"] += PausedTime

def check_timer():
    if GAME["screen"] != "PLAY" or GAME["paused"]:
        return 
    CHALLENGE = GAME["challenge"]
    Elapsed = time.perf_counter() - CHALLENGE["start"]
    if CHALLENGE.get("phase") == "SHOW":
        if Elapsed >= CHALLENGE["mem_dur"]:
            CHALLENGE["phrase"] = "IN"
            CHALLENGE["start"] = time.perf_counter()

    elif Elapsed >= CHALLENGE["limit"]:
        finish_challenge((False, 0, Elapsed, "OUT OF TIME"))

#drawing the buttons and gui stuff
def text(Message, Y, Font = "body", Color = ag.TEXT):
    ag.draw_text(
        SCREEN,
        Message,
        FONTS[Font],
        Color,
        center=(WIDTH //2, Y)
    )

def wrapped(Message, Y):
    Line = ""
    for Word in Message.split():
        if FONTS["body"].size(Line + " " + Word)[0] > WIDTH - 120:
            text(Line, Y)
            Y += 32
            Line = Word 
        else:
            Line = (Line + " " + Word).strip()
    text(Line, Y)

def button(Label, Y, Action, Value=None, X=250, Width=500):
    Rect = pygame.Rect(X, Y, Width, 46)
    ag.draw_button(
        SCREEN,
        Rect,
        Label,
        FONTS["small"],
        pygame.mouse.get_pos()
    )
    BUTTONS.append((Rect, Action, Value))

def draw_play():
    CHALLENGE = GAME["challenge"]
    RUN = GAME["run"]
    text(CHALLENGE["name"].upper(), 80, "head", ag.ACCENT)
    Showing = CHALLENGE.get("phase") == "SHOW"
    Total = CHALLENGE["limit"]
    if Showing:
        Total = CHALLENGE["mem_dur"]
    Now = time.perf_counter()
    if GAME["paused"]:
        Now = GAME["pause_start"]
    if not RUN["hide_timer"]:
        Left = Total - (Now, CHALLENGE["start"])
        if Left < 0:
            Left = 0
        text(f"{Left:.1f}s", 120, "body", ag.MUTED)
    Kind = CHALLENGE["type"]
    Typed = GAME["typed"] + "_"
    if Kind == "MEM":
        if Showing:
            text("MEMORISE", 220)
            text(CHALLENGE["show"], 300, "title")
        else:
            text("TYPE IT:", 220)
            text(Typed, 300, "head")
    elif Kind == "MATH_OP":
        N = CHALLENGE["nums"]
        text(f"Round {CHALLENGE['cur']}/{CHALLENGE['total']}", 180)
        text(f"{N[0]} ? {N[1]} ? {N[2]} = {CHALLENGE['target']}", 280, "title")
        button("[S] SEEN BEFORE", 400, word_answer, True, 180, 300)
        button("[N] NEW WORD", 400, word_answer, False, 520, 300)
    elif Kind == "CODE":
        text(
            f"Crack the {CHALLENGE['digit']}-digit code. G = right spot, Y = wrong spot",
            170,
            "small"
        )
        Y = 210
        for Guess, Marks in CHALLENGE["guesses"]:
            text(" ".join(Guess) + "   " + " ".join(Marks), Y, "head")
            Y += 40
        text(Typed, 480, "head")
    elif Kind == "GRID":
        if Showing:
            text("MEMORISE THE LIT NODES", 160)
        else:
            text("Click the nodes, then press ENTER", 160)
        StartX = (WIDTH - CHALLENGE["size"] * 62) // 2
        for Row in range(CHALLENGE["size"]):
            for Col in range(CHALLENGE["size"]):
                Rect = pygame.Rect(
                    StartX + Col * 62,
                    200 + Row * 62,
                    54,
                    54
                )
                CHALLENGE["rects"][(Row, Col)] = Rect 
                Color = ag.PANEL
                if Showing and (Row, Col) in CHALLENGE["lit"]:
                    Color = ag.ACCENT
                elif not Showing and (Row, Col) in CHALLENGE["sel"]:
                    Color = ag.ACCENT
                pygame.draw.rect(SCREEN, Color, Rect, border_radius=6)
                pygame.draw.rect(SCREEN, ag.BORDER, Rect, 2, border_radius=6)
    
def draw():
    BUTTONS.clear()
    SCREEN.fill(ag.BG)
    ag.draw_text_rain(SCREEN, FONTS["small"], WIDTH, HEIGHT)
    Name = GAME["screen"]
    RUN = GAME["run"]
    if GAME["paused"]:
        text("Paused - Press ESC", 300, "title")
        button("Quit to Menu", 380, quit_run)
    else:
        if RUN is not None and Name not in ("MENU", "STATS", "PERM", "END"):
            Status = (
                f"{rl.sector_name(RUN['sector'])} |"
                f"Lives {RUN['lives']} |"
                f"Score {RUN['score']} |"
                f"Combo {RUN['combo']} |"
            )
            text(Status, 30, "small", ag.MUTED)
        if Name == "MENU":
            text("OVERCLOCK", 130, "title", ag.ACCENT)
            button("[1] NEW RUN", 240, new_run, False)
            button("[2] ENDLESS", 300, new_run, True)
            button("[3] PERMANENT SHOP", 360, go, "PERM")
            button("[4] STATISTICS", 420, go, "STATS")
            button("[5] QUIT", 480, quit_game)
        elif Name == "STATS":
            text("STATISTICS", 150, "head")
            text(f"Runs: {SAVE['runs']}", 240)
            text(f"Best Score: {SAVE['best']}", 290)
            button("[ENTER] BACK", 420, go, "MENU")
        elif Name == "PERM":
            text(f"BANK: {SAVE['bank']}", 130, "head")
            Y = 200 
            for Number, Item in enumerate(rl.PERMANENTSHOP, 1):
                Label = (
                    f"[{Number}] {Item['name']}"
                    f"Lv{SAVE[Item['key']]} - "
                    f"{rl.perm_cost(Item, SAVE)}"
                )
                button(Label, Y, buy_permanent, Item)
                Y += 60
            button("[4] BACK", Y, go, "MENU")
        elif Name == "INTRO":
            if RUN["mode"] == "BOSS":
                BOSS = RUN["boss_queue"][RUN["boss_index"]]
                text(BOSS["name"], 180, "title", ag.BAD)
                text(BOSS["line"], 240)
            else:
                MOD = rl.MODIFIERS[RUN["mod"]]
                text(
                    MOD["label"] + ": " + MOD["description"],
                    200
                )
            text("Next: " + current_name(), 300, "head")
            button("[1] START", 400, start_challenge, False)
            if RUN["mode"] != "BOSS":
                button("[2] OVERCLOCK (TIME ▼ | SCORE ▲)", 460, start_challenge, True)
        elif Name == "PLAY":
            draw_play()
        elif Name == "RESULT":
            Passed, Accuracy, Info, Points = GAME["result"]

            if Passed:
                text("SUCCESS", 180, "title", ag.ACCENT)
            else:
                text("Failed", 180, "title", ag.BAD)
            text(f"Accuracy : {Accuracy * 100:.0f}% + {Points}", 260)
            wrapped(Info, 310)
            button("[ENTER] Continue", 430, continue_result)
        elif Name == "UPGRADE":
            text("UPGRADES", 120, "head")
            Y = 180
            for Number, Key in enumerate(rl.RUNUPGRADES, 1):
                Item = rl.RUNUPGRADES[Key]
                Cost = Item["cost"] + RUN["upgrades"][Key] * 90
                Label = f"[{Number}] {Item['name']} ({Item['description']}) - {Cost}"
                button(Label, Y, buy_upgrade, Key)
                Y += 60
            button("[5] NEXT Sector", Y + 20, go, "INTRO")
        elif Name == "EVENT" or NAME == "BYPASS":
            EVENT = RUN["event"]
            text(EVENT["title"], 200, "title")
            wrapped(EVENT["text"], 280)
            if Name == "EVENT":
                button("[ENTER] CONTINUE", 420, go, "INTRO")
            else:
                button("[ENTER] SKIP SECTOR", 420, use_bypass)
        elif Name == "END":
            Title = "YOU ESCAPED"
            if GAME["next"] == "GAME_OVER":
                Title = "GAME OVER"
            text(Title, 220, "title", ag.ACCENT)
            text(f"Score {RUN['score']} Bank {SAVE['bank']}", 300)
            button("[ENTER] MENU", 420, go, "MENU")
    SCREEN.blit(CRT, (0,0))
    pygame.display.flip()

def quit_run(Value):
    GAME["paused"] = False 
    GAME["run"] = None 
    go("MENU")

#handling the inputs
def press(Number):
    Rect, Action, Value = BUTTONS[Number]
    BUTTONS.clear()
    Action(Value)

def handle_click(Pos):
    for Number in range(len(BUTTONS)):
        if BUTTONS[Number][0].collidepoint(Pos):
            press(Number)
            return
        CHALLENGE = GAME["challenge"]
        if GAME["screen"] == "PLAY" and not GAME["paused"] and CHALLENGE["type"] == "GRID" and CHALLENGE["phase"] == "IN":
            for Cell, Rect in CHALLENGE["rects"].items():
                if Rect.collidepoint(Pos):
                    if Cell in CHALLENGE["sel"]:
                        CHALLENGE["sel"].remove(Cell)
                    else:
                        CHALLENGE["sel"].add(Cell)
def handle_key(Event):
    Name = GAME["screen"]
    if Event.key == pygame.K_ESCAPE and GAME["run"] is not None and Name not in ("MENU", "STATS", "PERM", "END"):
            toggle_pause()
            return 
    if GAME["paused"]:
        return 
    TypingTest = False 
    if Name == "PLAY":
        if GAME["challenge"]["type"] == "TYPE":
            TypingTest = True 
    if Event.key == pygame.K_m and not TypingTest:
        ag.toggle_music()
        ag.start_music()
        return 
    if Name != "PLAY":
        Number = Event.key - pygame.K_1
        if Event.key == pygame.K_RETURN:
            Number = 0
        if Number >= 0 and Number < len(BUTTONS):
            press(Number)
        return  
    CHALLENGE = GAME["challenge"]
    if CHALLENGE.get("phase") == "SHOW":
        return 
    if CHALLENGE["type"] == "WORD":
        if Event.key == pygame.K_s:
            word_answer(True)
        elif Event.key == pygame.K_n:
            word_answer(False)
    elif Event.key == pygame.K_RETURN:
        submit()
    elif Event.key == pygame.K_BACKSPACE:
        GAME["typed"] = GAME["typed"][:-1]
    elif Event.unicode.isprintable():
        GAME["typed"] += Event.unicode
#the main loop
def main():
    while GAME["running"]:
        CLOCK.tick(60)
        check_timer()
        for Event in pygame.event.get():
            if Event.type == pygame.QUIT:
                GAME["running"] = False
            elif Event.type == pygame.MOUSEBUTTONDOWN and Event.button == 1:
                handle_click(Event.pos)
            elif Event.type == pygame.KEYDOWN:
                handle_key(Event)
        draw()
    pygame.quit()

if __name__ == "__main__":
    main()