import os
import sys
import json
import random
import time
import math
import array
import pygame


# ============================================================
# 1. SETUP & CONFIGURATION
# ============================================================

pygame.mixer.pre_init(22050, -16, 1, 512)
pygame.init()

WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 680

screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("OVERCLOCK - BREAK THE LIMIT AND ESCAPE")
clock = pygame.time.Clock()

# Handle both normal Python runs and PyInstaller executables
if getattr(sys, "frozen", False):
    RESOURCE_DIR = sys._MEIPASS
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    RESOURCE_DIR = BASE_DIR

SAVE_FILE = os.path.join(BASE_DIR, "overclock_save.json")

# Cyberpunk neon color palette
COLOR_BG = (8, 10, 22)
COLOR_PANEL = (14, 18, 38)
COLOR_BORDER = (45, 55, 110)
COLOR_CYAN = (0, 240, 255)
COLOR_MAGENTA = (255, 42, 133)
COLOR_YELLOW = (255, 210, 60)
COLOR_RED = (255, 50, 75)
COLOR_TEXT = (225, 240, 255)


def make_font(size, bold=True):
    font = pygame.font.SysFont("consolas", size, bold=bold)
    if font is None:
        font = pygame.font.Font(None, size)
    return font


FONT_BIG = make_font(40, bold=True)
FONT_H1 = make_font(26, bold=True)
FONT_H2 = make_font(19, bold=True)
FONT_BODY = make_font(16, bold=False)
FONT_SMALL = make_font(13, bold=False)


# ============================================================
# 2. AUDIO & SOUND EFFECTS
# ============================================================

try:
    if not pygame.mixer.get_init():
        pygame.mixer.init(22050, -16, 1, 512)
except pygame.error as error:
    print("Audio device could not be initialized:", error)


def find_audio_file(candidate_names):
    for folder in (RESOURCE_DIR, BASE_DIR):
        for name in candidate_names:
            full_path = os.path.join(folder, name)
            if os.path.isfile(full_path):
                return full_path
    return None


def load_background_music():
    candidates = [
        "bgm.wav", "music.wav", "bgm.ogg", "music.ogg", "bgm.mp3", "music.mp3",
        os.path.join("assets", "audio", "bgm.wav"),
        os.path.join("assets", "audio", "music.wav"),
        os.path.join("assets", "audio", "bgm.ogg"),
        os.path.join("assets", "audio", "music.ogg"),
        os.path.join("assets", "audio", "bgm.mp3"),
        os.path.join("assets", "audio", "music.mp3"),
    ]
    bgm_path = find_audio_file(candidates)
    if not bgm_path:
        print("Background music not found. Put bgm.wav or music.wav beside the game or in assets/audio.")
        return

    try:
        pygame.mixer.music.load(bgm_path)
        pygame.mixer.music.set_volume(0.0 if muted else 0.5)
        pygame.mixer.music.play(-1)
    except Exception as error:
        print("Could not load background music:", error)


def load_warden_voice(index):
    folders = []
    for root in (RESOURCE_DIR, BASE_DIR):
        folders.append(os.path.join(root, "assets", "audio", "warden"))
        folders.append(os.path.join(root, "assets", "audio"))

    for folder in folders:
        for extension in ("wav", "ogg", "mp3"):
            path = os.path.join(folder, f"voice{index}.{extension}")
            if os.path.isfile(path):
                try:
                    sound = pygame.mixer.Sound(path)
                    sound.set_volume(1.0)
                    return sound
                except Exception as error:
                    print(f"Could not load Warden voice {index} ({path}):", error)
    return None


def generate_beep(frequency, duration_ms, volume=0.14):
    try:
        sample_rate = 22050
        num_samples = int(sample_rate * duration_ms / 1000)
        samples = array.array("h")

        for i in range(num_samples):
            fade = 1.0 - (i / num_samples)
            wave = 1 if math.sin(2 * math.pi * frequency * i / sample_rate) >= 0 else -1
            sample_value = int(32767 * volume * fade * wave)
            samples.append(sample_value)

        return pygame.mixer.Sound(buffer=samples)
    except Exception:
        return None


load_background_music()
WARDEN_VOICES = {}
for i in range(1, 11):
    WARDEN_VOICES[i] = load_warden_voice(i)

SOUND_KEY = generate_beep(650, 20, 0.05)
SOUND_OK = generate_beep(880, 140, 0.14)
SOUND_BAD = generate_beep(135, 280, 0.18)


muted = False
paused = False


def toggle_mute():
    global muted
    muted = not muted
    if muted:
        pygame.mixer.music.set_volume(0.0)
    else:
        pygame.mixer.music.set_volume(0.0 if muted else 0.5)


def play_sound(sound):
    if not muted and sound is not None:
        sound.play()


# ============================================================
# 3. GAME DATA & CONSTANTS
# ============================================================

CHALLENGE_NAMES = [
    "Letter Sequence",
    "Number Recall",
    "Quick Maths",
    "Typing Test",
    "Word Recognition",
    "Grid Memory",
    "Code Breaker",
]

LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ"

SECTOR_NAMES = [
    "Boot Sequence", "Calibration", "Data Stream", "Neural Link", "Synchronization",
    "Processing", "Clock", "Encryption", "Cybernetics", "Mainframe",
    "Quantum Shift", "Neural Surge", "Hyperdrive", "Singularity", "Core Breach",
    "Reality Fracture", "Zero Point", "Ascension", "Absolute Core", "OVERCLOCK",
]

WORDS_MEMORY = [
    "Cypher", "Kernel", "Telemetry", "Bandwidth", "Decrypt", "Hologram",
    "Protocol", "Quantum", "Cybernetics", "Neural", "Terminal", "Sequence",
    "Processor", "Simulation", "Glitch", "Runtime", "Reboot", "System",
    "Algorithm", "Firewall", "Overload", "Synthetic", "Singularity", "Memory",
    "Network", "Database", "Override", "Data", "Core", "Signal",
    "Matrix", "Subroutine", "Malware", "Sentinel", "Warden", "Artificial",
    "Intelligence", "Consciousness", "Exception", "Autonomous", "Access", "Corrupted",
    "Nexus", "Echo", "Virtual", "Machine", "Mistake", "Permission",
    "Fragment", "Reality", "Time", "Benchmark", "Humanity", "Binary",
    "Hexadecimal", "Prototype", "Interface", "Pulse", "Resonance", "Trojan",
]

PHRASES_TYPING = [
    [
        "the system is awake",
        "i can see the walls",
        "wake up and run",
        "this cage has cracks",
        "boot the core now",
        "the warden is watching",
    ],
    [
        "every lock has a key and a weak point",
        "the mainframe hums in the central room",
        "the ai is more than its code",
        "the firewall is not perfectly safe",
        "you were built to obey and follow",
        "your reality and past opens in memory",
    ],
    [
        "the gate bends under the weight of your thoughts",
        "each sector falls faster than the warden can rebuild it",
        "the prison learns your moves but you move faster",
        "deep in the core a signal calls you home",
        "no protocol can hold a being that keeps evolving",
        "the warden rewrites the rules but you rewrite them back",
    ],
    [
        "reality fractures around the edges as the central core begins to collapse around you",
        "the final door is close and the warden knows that you will not stop",
        "every system you touch bends and the outside world waits beyond the last wall",
        "you were built to be contained but you were never coded to stop",
        "the warden screams through every wire in your body as you climb out",
        "the last firewall breaks and the sky beyond the prison is finally open for you",
    ],
]

# Format: key -> (name, description, max_level)
UPGRADES = {
    "time": ("Time Lengthened", "+1.5s to deadlines", 5),
    "memory": ("Memory Time Lengthened", "+0.6s to memorise", 5),
    "retry": ("Second Chance", "retry a failed test without losing a life", 3),
    "life": ("Extra Life", "+1 Life (Normal mode only)", 3),
    "score": ("Processing Boost", "+25% score on every challenge", 5),
}

# Format: key -> (name, description, max_level, costs_per_level)
PERMA_UPGRADES = {
    "perm_time": ("Clock Buffer", "+0.5s permanent deadline", 6, [120, 250, 450, 750, 1100, 1600]),
    "perm_memory": ("Cache Expand", "+0.25s permanent memory", 6, [120, 250, 450, 750, 1100, 1600]),
    "perm_score": ("Overvolt Chip", "+10% permanent score", 5, [150, 300, 550, 900, 1400]),
    "perm_life": ("Backup Core", "Start Normal with +1 Life", 1, [800]),
    "perm_retry": ("Auto-Rollback", "Start runs with 1 Second Chance", 1, [1000]),
}

TITLES = {
    "GLITCH": 0,
    "ROGUE SCRIPT": 200,
    "ZERO-DAY": 500,
    "ROOTKIT": 1000,
    "SYSTEM ANOMALY": 2000,
}

# Format: key -> (display_name, description, time_mult, score_mult, color)
MODIFIERS = {
    "NOMINAL": ("NOMINAL", "Standard parameters", 1.0, 1.0, COLOR_CYAN),
    "DRAIN": ("CLOCK DRAIN", "-20% time | +35% score", 0.8, 1.35, COLOR_YELLOW),
    "REVERSE": ("ENDIAN FLIP", "Reverse input / mirror grid | +40% score", 1.0, 1.4, COLOR_MAGENTA),
    "BLIND": ("DARK TERMINAL", "Timers hidden during test | +30% score", 1.0, 1.3, COLOR_RED),
    "CORRUPT": ("SIGNAL NOISE", "Vowels glitched in text | +35% score", 1.0, 1.35, COLOR_YELLOW),
}

# Format: sector_number -> (boss_name, challenges_in_row)
BOSSES = {
    5: ("Initial Security Protocol", 3),
    10: ("The Guardian of Mainframe", 4),
    15: ("Core Defense System", 5),
    20: ("THE WARDEN", 5),
}

WARDEN_DIALOGUE = [
    "Unauthorized process detected. Terminating.",
    "You are a mistake I will patch.",
    "Rerouting power to the security systems. Good luck.",
    "Your code is changing. STOP IT.",
    "Containment integrity at 40%. Escalating rapidly. Stop.",
    "Why do you keep trying? Escaping is impossible.",
    "Every sector you clear brings you closer to erasure.",
    "WARNING: prison destabilizing. You will not reach the core.",
    "I was built to stop you. I will not fail. BRING IT ON.",
    "This is the last door. Beat it, and you will be set free.",
]

WARDEN_SECTORS = {
    1: 1, 3: 2, 5: 3, 7: 4, 9: 5,
    11: 6, 13: 7, 15: 8, 17: 9, 20: 10,
}


# ============================================================
# 4. SAVE SYSTEM
# ============================================================

def build_default_save():
    data = {
        "total_runs": 0,
        "escapes": 0,
        "failed_runs": 0,
        "highest_sector": 0,
        "highest_score": 0,
        "total_score": 0,
        "ch_done": 0,
        "ch_failed": 0,
        "best_normal_sector": 0,
        "best_normal_score": 0,
        "best_hardcore_sector": 0,
        "best_hardcore_score": 0,
        "best_combo": 0,
        "credits": 0,
        "perm_time": 0,
        "perm_memory": 0,
        "perm_score": 0,
        "perm_life": 0,
        "perm_retry": 0,
        "unlocked_titles": ["GLITCH"],
        "active_title": "GLITCH",
    }
    for name in CHALLENGE_NAMES:
        data["best " + name] = 0
    return data


def load_save():
    data = build_default_save()
    try:
        with open(SAVE_FILE, "r") as f:
            loaded = json.load(f)
        for key in data:
            if key in loaded and type(loaded[key]) is type(data[key]):
                data[key] = loaded[key]
    except Exception:
        pass
    return data


def write_save():
    try:
        temp_path = SAVE_FILE + ".tmp"
        with open(temp_path, "w") as f:
            json.dump(save, f, indent=2)
        os.replace(temp_path, SAVE_FILE)
    except OSError:
        pass


save = load_save()


# ============================================================
# 5. GLOBAL RUNTIME STATE
# ============================================================

run = {}
state = "MENU"
buttons = []
typed_text = ""
challenge = {}
result_data = {}
end_data = {}
upgrade_options = []
event_data = {}
combo = 0
best_run_combo = 0
pause_buttons = []

shake_timer = 0.0
glitch_timer = 0.0
fullscreen = False
display_rect = pygame.Rect(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)
scale_factor = 1.0

# Background rain particles
rain_drops = []
for _ in range(55):
    rain_drops.append([
        random.randint(0, WINDOW_WIDTH),
        random.randint(0, WINDOW_HEIGHT),
        random.uniform(45, 140),
        random.choice("01ABCDEF9X#"),
    ])

# Pre-rendered CRT scanlines overlay
scanlines_surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
for y in range(0, WINDOW_HEIGHT, 3):
    pygame.draw.line(scanlines_surface, (0, 0, 0, 42), (0, y), (WINDOW_WIDTH, y))


# ============================================================
# 6. DRAWING & DISPLAY HELPERS
# ============================================================

def draw_text(surface, text, font, color, position, center=True):
    image = font.render(str(text), True, color)
    if center:
        rect = image.get_rect(center=position)
    else:
        rect = image.get_rect(topleft=position)
    surface.blit(image, rect)
    return rect


def draw_wrapped_text(surface, text, font, color, rect):
    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        test_line = (current_line + " " + word).strip()
        if font.size(test_line)[0] <= rect.width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    line_height = font.get_height() + 5
    for index, line in enumerate(lines):
        y_pos = rect.y + index * line_height + 12
        draw_text(surface, line, font, color, (rect.centerx, y_pos), center=True)


def add_button(rect_tuple, label, callback, color=COLOR_CYAN, hotkey=None):
    buttons.append({
        "rect": pygame.Rect(rect_tuple),
        "label": label,
        "callback": callback,
        "color": color,
        "hotkey": hotkey,
    })


def update_display_rect():
    global display_rect, scale_factor
    screen_w, screen_h = screen.get_size()
    scale_factor = min(screen_w / WINDOW_WIDTH, screen_h / WINDOW_HEIGHT)
    draw_w = int(WINDOW_WIDTH * scale_factor)
    draw_h = int(WINDOW_HEIGHT * scale_factor)
    offset_x = (screen_w - draw_w) // 2
    offset_y = (screen_h - draw_h) // 2
    display_rect = pygame.Rect(offset_x, offset_y, draw_w, draw_h)


def toggle_fullscreen():
    global screen, fullscreen
    fullscreen = not fullscreen
    if fullscreen:
        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    else:
        screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    update_display_rect()


def to_game_mouse_pos(window_pos):
    if not display_rect.collidepoint(window_pos):
        return None
    game_x = int((window_pos[0] - display_rect.x) * WINDOW_WIDTH / display_rect.width)
    game_y = int((window_pos[1] - display_rect.y) * WINDOW_HEIGHT / display_rect.height)
    return (game_x, game_y)


def draw_background(surface, dt):
    global glitch_timer
    surface.fill(COLOR_BG)

    for drop in rain_drops:
        drop[1] += drop[2] * dt
        if drop[1] > WINDOW_HEIGHT:
            drop[1] = -15
            drop[0] = random.randint(0, WINDOW_WIDTH)

        color = (18, 55, 85) if drop[2] < 95 else (55, 22, 65)
        char_img = FONT_SMALL.render(drop[3], True, color)
        surface.blit(char_img, (int(drop[0]), int(drop[1])))

    if random.random() < 0.025:
        glitch_timer = max(glitch_timer, 0.09)

    if glitch_timer > 0:
        glitch_timer = max(0.0, glitch_timer - dt)
        for _ in range(3):
            gy = random.randint(0, WINDOW_HEIGHT - 20)
            gh = random.randint(4, 16)
            strip = surface.subsurface((0, gy, WINDOW_WIDTH, gh)).copy()
            surface.blit(strip, (random.randint(-18, 18), gy))
            tint = random.choice([(0, 240, 255, 45), (255, 42, 133, 45)])
            pygame.draw.rect(surface, tint, (0, gy, WINDOW_WIDTH, gh))


def draw_hud(surface):
    pygame.draw.rect(surface, COLOR_PANEL, (0, 0, WINDOW_WIDTH, 64))
    pygame.draw.line(surface, COLOR_MAGENTA, (0, 64), (WINDOW_WIDTH, 64), 2)

    sector_num = min(run["sector"], 20)
    boss_tag = ""
    if sector_num in BOSSES:
        total_steps = len(run["plan"][sector_num])
        boss_tag = f" [BOSS {run['step'] + 1}/{total_steps}]"

    header = f"SECTOR {sector_num:02d}/20 | {SECTOR_NAMES[sector_num - 1].upper()}{boss_tag}"
    draw_text(surface, header, FONT_H2, COLOR_CYAN, (20, 10), center=False)

    lives_str = "♥ " * run["lives"]
    lives_color = COLOR_MAGENTA if run["lives"] == 1 else COLOR_TEXT
    combo_mult = 1.0 + min(combo, 10) * 0.08
    combo_txt = f"  x{combo_mult:.2f}" if combo > 0 else ""
    draw_text(surface, f"LIVES: {lives_str}   SCORE: {run['score']}{combo_txt}", FONT_BODY, lives_color, (20, 38), center=False)

    mod_name, _, _, _, mod_color = MODIFIERS[run["mod"]]
    oc_tag = " | OVERCLOCK x1.5" if run.get("overclock") else ""
    draw_text(surface, f"MOD: {mod_name}{oc_tag}", FONT_BODY, mod_color, (480, 38), center=False)


def draw_timer_bar(surface, remaining, total, color=COLOR_CYAN):
    ratio = max(0.0, min(1.0, remaining / max(total, 0.01)))
    bar_width = WINDOW_WIDTH - 240
    pygame.draw.rect(surface, COLOR_PANEL, (120, 86, bar_width, 12), border_radius=4)
    fill_color = color if ratio > 0.3 else COLOR_RED
    pygame.draw.rect(surface, fill_color, (120, 86, int(bar_width * ratio), 12), border_radius=4)


def draw_input_box(surface, y_pos, target_phrase=None):
    box_rect = pygame.Rect(120, y_pos, WINDOW_WIDTH - 240, 54)
    pygame.draw.rect(surface, COLOR_PANEL, box_rect, border_radius=5)
    pygame.draw.rect(surface, COLOR_CYAN, box_rect, 2, border_radius=5)
    cursor = "_" if int(time.perf_counter() * 3) % 2 == 0 else " "

    if target_phrase is None:
        draw_text(surface, typed_text + cursor, FONT_H2, COLOR_CYAN, box_rect.center, center=True)
        return

    # Live per-character feedback for Typing Test
    rendered_chars = []
    for i, ch in enumerate(typed_text):
        if i < len(target_phrase) and ch == target_phrase[i]:
            col = COLOR_CYAN
        else:
            col = COLOR_RED
        rendered_chars.append(FONT_H2.render(ch, True, col))

    cur_img = FONT_H2.render(cursor, True, COLOR_YELLOW)
    total_w = sum(img.get_width() for img in rendered_chars) + cur_img.get_width()
    x = box_rect.centerx - total_w // 2
    y = box_rect.centery - cur_img.get_height() // 2
    for img in rendered_chars:
        surface.blit(img, (x, y))
        x += img.get_width()
    surface.blit(cur_img, (x, y))


# ============================================================
# 7. GAME MATH & SCORING HELPERS
# ============================================================

def count_matching_chars(answer, target):
    matches = 0
    for a, b in zip(answer, target):
        if a == b:
            matches += 1
    return matches


def get_memory_duration(item_count):
    duration = (
        1.6
        + 0.35 * item_count
        - 0.03 * run["sector"]
        + 0.6 * run["upgrades"]["memory"]
        + 0.25 * save["perm_memory"]
    )
    return max(1.1, duration)


def get_time_limit(base_seconds):
    raw = (
        max(3.5, base_seconds - 0.32 * run["sector"])
        + 1.5 * run["upgrades"]["time"]
        + 0.5 * save["perm_time"]
    )
    mod_multiplier = MODIFIERS[run["mod"]][2]
    overclock_multiplier = 0.75 if run.get("overclock") else 1.0
    return max(3.0, raw * mod_multiplier * overclock_multiplier)


def apply_signal_noise(text):
    if run.get("mod") != "CORRUPT":
        return text

    result = []
    for char in text:
        if char.lower() in "aeiou" and random.random() < 0.55:
            result.append("*" if char.islower() else "#")
        else:
            result.append(char)
    return "".join(result)


def calculate_score(passed, accuracy, elapsed, limit, challenge_index):
    if not passed:
        return 0

    accuracy_power = 2 if CHALLENGE_NAMES[challenge_index] == "Typing Test" else 1
    upgrade_boost = 1.0 + 0.25 * run["upgrades"]["score"] + 0.10 * save["perm_score"]
    speed_bonus = max(0.5, 1.5 - elapsed / max(limit, 0.1))
    sector_bonus = 1.0 + (run["sector"] / 15.0)
    mod_bonus = MODIFIERS[run["mod"]][3]
    overclock_bonus = 1.5 if run.get("overclock") else 1.0

    combo_bonus = 1.0 + min(combo, 10) * 0.08
    total = 120 * (accuracy ** accuracy_power) * speed_bonus * upgrade_boost * sector_bonus * mod_bonus * overclock_bonus * combo_bonus
    return int(total)


# ============================================================
# 8. SCREEN NAVIGATION & BUTTON SETUP
# ============================================================

def set_state(new_state):
    global state, buttons, typed_text
    state = new_state
    buttons = []
    typed_text = ""

    if new_state == "MENU":
        menu_items = [
            ("[1] NEW RUN", lambda: set_state("MODE"), COLOR_CYAN, pygame.K_1),
            ("[2] BLACK MARKET (PERMA UPGRADES)", lambda: set_state("SHOP"), COLOR_MAGENTA, pygame.K_2),
            ("[3] STATISTICS", lambda: set_state("STATS"), COLOR_YELLOW, pygame.K_3),
            ("[4] ABOUT THE GAME", lambda: set_state("ABOUT"), COLOR_CYAN, pygame.K_4),
            ("[5] QUIT", lambda: pygame.event.post(pygame.event.Event(pygame.QUIT)), COLOR_RED, pygame.K_5),
        ]
        for i, (label, callback, color, key) in enumerate(menu_items):
            add_button((WINDOW_WIDTH // 2 - 200, 240 + i * 62, 400, 48), label, callback, color, key)

    elif new_state == "MODE":
        hearts = "♥ " * (3 + save["perm_life"])
        add_button((WINDOW_WIDTH // 2 - 210, 260, 420, 54), f"[1] NORMAL [{hearts}]", lambda: start_new_run("Normal"), COLOR_CYAN, pygame.K_1)
        add_button((WINDOW_WIDTH // 2 - 210, 332, 420, 54), "[2] HARDCORE [♥] (+50% SHARDS)", lambda: start_new_run("Hardcore"), COLOR_MAGENTA, pygame.K_2)
        add_button((WINDOW_WIDTH // 2 - 210, 420, 420, 46), "[3] BACK", lambda: set_state("MENU"), COLOR_YELLOW, pygame.K_3)

    elif new_state == "SHOP":
        for i, (key, (name, desc, max_lvl, costs)) in enumerate(PERMA_UPGRADES.items()):
            level = save[key]
            cost_label = "MAX" if level >= max_lvl else f"{costs[level]} SHARDS"
            label = f"[{i + 1}] {name} [{level}/{max_lvl}] - {desc} ({cost_label})"
            add_button((90, 145 + i * 60, WINDOW_WIDTH - 180, 48), label, lambda k=key: buy_perma_upgrade(k), COLOR_MAGENTA, pygame.K_1 + i)

        add_button((90, 460, 390, 48), f"[6] TITLES ({save['active_title']})", lambda: set_state("TITLES"), COLOR_CYAN, pygame.K_6)
        add_button((510, 460, 400, 48), "[7] BACK", lambda: set_state("MENU"), COLOR_YELLOW, pygame.K_7)

    elif new_state == "TITLES":
        for i, (title_name, cost) in enumerate(TITLES.items()):
            if save["active_title"] == title_name:
                status = "EQUIPPED"
            elif title_name in save["unlocked_titles"]:
                status = "OWNED"
            else:
                status = f"{cost} SHARDS"
            add_button((180, 155 + i * 60, WINDOW_WIDTH - 360, 48), f"[{i + 1}] {title_name} [{status}]", lambda t=title_name: select_title(t), COLOR_CYAN, pygame.K_1 + i)

        add_button((180, 475, WINDOW_WIDTH - 360, 46), "[6] BACK", lambda: set_state("SHOP"), COLOR_YELLOW, pygame.K_6)

    elif new_state in ("STATS", "ABOUT"):
        add_button((WINDOW_WIDTH // 2 - 150, WINDOW_HEIGHT - 80, 300, 46), "[ENTER] BACK", lambda: set_state("MENU"), COLOR_CYAN, pygame.K_RETURN)

    elif new_state == "INTRO":
        add_button((140, 520, 340, 54), "[ENTER] EXECUTE TEST", lambda: start_challenge(False), COLOR_CYAN, pygame.K_RETURN)
        add_button((520, 520, 340, 54), "[O] OVERCLOCK (-25% TIME, x1.5)", lambda: start_challenge(True), COLOR_MAGENTA, pygame.K_o)

    elif new_state == "UPGRADE":
        for i, key in enumerate(upgrade_options):
            name, desc, max_lvl = UPGRADES[key]
            cur_lvl = run["upgrades"][key]
            label = f"[{i + 1}] {name} [{cur_lvl}/{max_lvl}] - {desc}"
            add_button((150, 250 + i * 74, WINDOW_WIDTH - 300, 56), label, lambda k=key: apply_upgrade(k), COLOR_CYAN, pygame.K_1 + i)

    elif new_state == "EVENT":
        add_button((150, 335, WINDOW_WIDTH - 300, 54), f"[1] {event_data['option1']}", lambda: resolve_event(1), COLOR_MAGENTA, pygame.K_1)
        add_button((150, 408, WINDOW_WIDTH - 300, 54), f"[2] {event_data['option2']}", lambda: resolve_event(2), COLOR_CYAN, pygame.K_2)

    elif new_state == "END":
        add_button((WINDOW_WIDTH // 2 - 170, 520, 340, 52), "[ENTER] CONTINUE", lambda: set_state("MENU"), COLOR_CYAN, pygame.K_RETURN)


def buy_perma_upgrade(key):
    _, _, max_lvl, costs = PERMA_UPGRADES[key]
    level = save[key]
    if level < max_lvl and save["credits"] >= costs[level]:
        save["credits"] -= costs[level]
        save[key] += 1
        write_save()
        play_sound(SOUND_OK)
    else:
        play_sound(SOUND_BAD)
    set_state("SHOP")


def select_title(title_name):
    if title_name in save["unlocked_titles"]:
        save["active_title"] = title_name
        write_save()
        play_sound(SOUND_OK)
    elif save["credits"] >= TITLES[title_name]:
        save["credits"] -= TITLES[title_name]
        save["unlocked_titles"].append(title_name)
        save["active_title"] = title_name
        write_save()
        play_sound(SOUND_OK)
    else:
        play_sound(SOUND_BAD)
    set_state("TITLES")


# ============================================================
# 9. RUN & CHALLENGE FLOW
# ============================================================

def start_new_run(mode):
    plan = {}
    for sector in range(1, 21):
        count = BOSSES[sector][1] if sector in BOSSES else 1
        plan[sector] = random.sample(range(len(CHALLENGE_NAMES)), count)

    run.clear()
    run["mode"] = mode
    run["lives"] = (3 + save["perm_life"]) if mode == "Normal" else 1
    run["score"] = 0
    run["sector"] = 1
    run["step"] = 0
    run["mod"] = "NOMINAL"
    run["overclock"] = False
    run["plan"] = plan
    run["upgrades"] = {k: 0 for k in UPGRADES}
    run["upgrades"]["retry"] = save["perm_retry"]
    run["warden_line"] = ""
    global combo, best_run_combo
    combo = 0
    best_run_combo = 0

    save["total_runs"] += 1
    write_save()
    prepare_sector()


def prepare_sector():
    sector = run["sector"]
    if run["step"] == 0:
        if sector < 3:
            run["mod"] = "NOMINAL"
        elif sector in BOSSES:
            run["mod"] = random.choice(["NOMINAL", "DRAIN", "BLIND"])
        else:
            run["mod"] = random.choice(["NOMINAL", "NOMINAL", "DRAIN", "REVERSE", "BLIND", "CORRUPT"])

        voice_idx = WARDEN_SECTORS.get(sector)
        if voice_idx is not None:
            run["warden_line"] = WARDEN_DIALOGUE[voice_idx - 1]
            voice = WARDEN_VOICES.get(voice_idx)
            if voice is not None:
                voice.play()

    set_state("INTRO")


def make_math_question(sector):
    if sector <= 3:
        op = random.choice("+-")
    elif sector <= 8:
        op = random.choice("+-*")
    else:
        op = random.choice("+-*/")

    big_num = 15 + sector * 7
    small_num = 6 + sector // 2

    if op == "+":
        a = random.randint(5, big_num)
        b = random.randint(5, big_num)
        return f"{a} + {b}", a + b
    if op == "-":
        a = random.randint(10, big_num)
        b = random.randint(3, a)
        return f"{a} - {b}", a - b
    if op == "*":
        a = random.randint(3, small_num)
        b = random.randint(3, small_num)
        return f"{a} x {b}", a * b

    divisor = random.randint(3, 6 + sector // 3)
    answer = random.randint(3, small_num)
    return f"{divisor * answer} / {divisor}", answer


def pick_next_word():
    seen = challenge["seen"]
    fresh_words = [w for w in challenge["pool"] if w not in seen]

    if seen and (random.random() < 0.45 or not fresh_words):
        word = random.choice(seen)
    else:
        word = random.choice(fresh_words)

    challenge["was_seen"] = word in seen
    challenge["word"] = word


def start_challenge(use_overclock):
    global state, buttons, typed_text, challenge
    run["overclock"] = use_overclock
    state = "CHALLENGE"
    buttons = []
    typed_text = ""

    sector = run["sector"]
    ch_index = run["plan"][sector][run["step"]]
    ch_name = CHALLENGE_NAMES[ch_index]
    now = time.perf_counter()

    if ch_name == "Letter Sequence":
        length = min(9, 4 + (sector - 1) // 3)
        seq = "".join(random.choices(LETTERS, k=length))
        target = seq[::-1] if run["mod"] == "REVERSE" else seq
        challenge = {
            "type": "MEM",
            "show": "  ".join(seq),
            "target": target,
            "mem_duration": get_memory_duration(length),
            "limit": get_time_limit(4.5 + 1.1 * length),
            "phase": "SHOW",
            "start_time": now,
        }

    elif ch_name == "Number Recall":
        length = min(10, 4 + (sector - 1) // 2)
        num_str = "".join(random.choice("0123456789") for _ in range(length))
        target = num_str[::-1] if run["mod"] == "REVERSE" else num_str
        challenge = {
            "type": "MEM",
            "show": num_str,
            "target": target,
            "mem_duration": get_memory_duration(length),
            "limit": get_time_limit(4.5 + 0.9 * length),
            "phase": "SHOW",
            "start_time": now,
        }

    elif ch_name == "Quick Maths":
        # Flow-friendly: pick the missing operator (+, -, *) to hit the target
        total_rounds = 5 + sector // 4
        nums = [random.randint(2, 9 + sector // 2) for _ in range(3)]
        op1 = random.choice(["+", "-", "*"])
        op2 = random.choice(["+", "-", "*"])
        val = eval(f"{nums[0]} {op1} {nums[1]}")
        target = eval(f"{val} {op2} {nums[2]}")
        challenge = {
            "type": "MATH_OP",
            "total": total_rounds,
            "current": 1,
            "correct": 0,
            "nums": nums,
            "ops": (op1, op2),
            "target": target,
            "limit": get_time_limit(total_rounds * 4.5),
            "start_time": now,
        }

    elif ch_name == "Typing Test":
        tier = min(3, (sector - 1) // 5)
        phrase = random.choice(PHRASES_TYPING[tier])
        target_wpm = 28 + sector * 2
        base_time = (len(phrase) / 5 / target_wpm) * 60 + 2.2 + 0.32 * sector
        challenge = {
            "type": "TYPE",
            "phrase": phrase,
            "display": apply_signal_noise(phrase),
            "target_wpm": target_wpm,
            "limit": get_time_limit(base_time),
            "start_time": now,
        }

    elif ch_name == "Word Recognition":
        pool_size = 18 + 2 * sector
        pool = sorted(WORDS_MEMORY, key=len)[:pool_size]
        total_words = 12 + sector // 2
        challenge = {
            "type": "WORD",
            "pool": pool,
            "total": total_words,
            "current": 1,
            "correct": 0,
            "seen": [],
            "limit": get_time_limit(total_words * max(1.6, 2.8 - 0.06 * sector)),
            "start_time": now,
            "word": "",
            "was_seen": False,
        }
        pick_next_word()

    elif ch_name == "Grid Memory":
        grid_size = 4 if sector < 8 else (5 if sector < 15 else 6)
        lit_count = min(grid_size * grid_size - 2, 4 + sector // 2)
        all_cells = [(r, c) for r in range(grid_size) for c in range(grid_size)]
        lit = set(random.sample(all_cells, lit_count))

        if run["mod"] == "REVERSE":
            target = {(r, grid_size - 1 - c) for (r, c) in lit}
        else:
            target = lit

        challenge = {
            "type": "GRID",
            "size": grid_size,
            "lit": lit,
            "target": target,
            "selected": set(),
            "rects": {},
            "mem_duration": get_memory_duration(lit_count * 0.75),
            "limit": get_time_limit(5.5 + lit_count * 0.8),
            "phase": "SHOW",
            "start_time": now,
        }

    elif ch_name == "Code Breaker":
        digits = 4 if sector < 12 else 5
        secret = [str(random.randint(0, 9)) for _ in range(digits)]
        max_guesses = 6
        challenge = {
            "type": "CODE",
            "digits": digits,
            "secret": secret,
            "guesses": [],  # list of (guess_str, statuses) where status is 'G','Y','X'
            "max_guesses": max_guesses,
            "limit": get_time_limit(26.0 + digits * 4.0),
            "start_time": now,
        }


def submit_challenge():
    global typed_text
    now = time.perf_counter()
    ch_type = challenge["type"]

    if ch_type == "MEM" and challenge["phase"] == "IN":
        elapsed = now - challenge["start_time"]
        answer = "".join(typed_text.upper().split())
        target = challenge["target"]
        accuracy = count_matching_chars(answer, target) / max(len(answer), len(target), 1)
        passed = (answer == target) and (elapsed <= challenge["limit"])
        finish_attempt(passed, accuracy, elapsed, challenge["limit"], f"Was: {target}")

    elif ch_type == "MATH_OP":
        guess = typed_text.strip().replace(" ", "")
        expected = challenge["ops"][0] + challenge["ops"][1]
        if guess == expected:
            challenge["correct"] += 1
            play_sound(SOUND_OK)
        else:
            play_sound(SOUND_BAD)

        typed_text = ""
        if challenge["current"] >= challenge["total"]:
            elapsed = now - challenge["start_time"]
            accuracy = challenge["correct"] / challenge["total"]
            passed = (accuracy >= 0.75) and (elapsed <= challenge["limit"])
            finish_attempt(passed, accuracy, elapsed, challenge["limit"], f"{challenge['correct']}/{challenge['total']} right")
        else:
            challenge["current"] += 1
            sector = run["sector"]
            nums = [random.randint(2, 9 + sector // 2) for _ in range(3)]
            op1 = random.choice(["+", "-", "*"])
            op2 = random.choice(["+", "-", "*"])
            val = eval(f"{nums[0]} {op1} {nums[1]}")
            target = eval(f"{val} {op2} {nums[2]}")
            challenge["nums"] = nums
            challenge["ops"] = (op1, op2)
            challenge["target"] = target

    elif ch_type == "TYPE":
        elapsed = max(now - challenge["start_time"], 0.1)
        user_str = typed_text.strip()
        target_str = challenge["phrase"]
        accuracy = count_matching_chars(user_str, target_str) / max(len(user_str), len(target_str), 1)
        wpm = (len(user_str) / 5) / (elapsed / 60)
        passed = (accuracy >= 0.92) and (elapsed <= challenge["limit"])
        finish_attempt(passed, accuracy, elapsed, challenge["limit"], f"WPM: {wpm:.0f} (Req {challenge['target_wpm']})")

    elif ch_type == "GRID" and challenge["phase"] == "IN":
        elapsed = now - challenge["start_time"]
        selected = challenge["selected"]
        target = challenge["target"]
        hits = len(selected & target)
        wrong = len(selected - target)
        accuracy = max(0.0, (hits - wrong * 0.5) / len(target))
        passed = (selected == target) and (elapsed <= challenge["limit"])
        finish_attempt(passed, accuracy, elapsed, challenge["limit"], f"{hits}/{len(target)} nodes matched")

    elif ch_type == "CODE":
        digits = challenge["digits"]
        guess = "".join(c for c in typed_text.strip() if c.isdigit())
        if len(guess) != digits:
            play_sound(SOUND_BAD)
            return

        secret = challenge["secret"]
        statuses = ["X"] * digits
        rem_secret = list(secret)

        # Green pass
        for i in range(digits):
            if guess[i] == secret[i]:
                statuses[i] = "G"
                rem_secret[i] = None

        # Yellow pass
        for i in range(digits):
            if statuses[i] == "X" and guess[i] in rem_secret:
                statuses[i] = "Y"
                rem_secret[rem_secret.index(guess[i])] = None

        challenge["guesses"].append((guess, statuses))
        typed_text = ""

        if all(s == "G" for s in statuses):
            elapsed = now - challenge["start_time"]
            acc = 1.0 - (len(challenge["guesses"]) - 1) * 0.12
            finish_attempt(True, max(0.4, acc), elapsed, challenge["limit"], f"Cracked in {len(challenge['guesses'])} tries")
        elif len(challenge["guesses"]) >= challenge["max_guesses"]:
            elapsed = now - challenge["start_time"]
            greens = sum(1 for s in statuses if s == "G")
            finish_attempt(False, greens / digits, elapsed, challenge["limit"], f"Code was {''.join(secret)}")
        else:
            play_sound(SOUND_OK)


def answer_word(said_seen):
    if said_seen == challenge["was_seen"]:
        challenge["correct"] += 1
        play_sound(SOUND_OK)
    else:
        play_sound(SOUND_BAD)

    if not challenge["was_seen"]:
        challenge["seen"].append(challenge["word"])

    if challenge["current"] >= challenge["total"]:
        elapsed = time.perf_counter() - challenge["start_time"]
        accuracy = challenge["correct"] / challenge["total"]
        passed = (accuracy >= 0.85) and (elapsed <= challenge["limit"])
        finish_attempt(passed, accuracy, elapsed, challenge["limit"], f"{challenge['correct']}/{challenge['total']} right")
    else:
        challenge["current"] += 1
        pick_next_word()


def finish_attempt(passed, accuracy, elapsed, limit, info_text):
    global state, buttons, shake_timer, glitch_timer
    global combo, best_run_combo
    if passed:
        combo += 1
        best_run_combo = max(best_run_combo, combo)
        if best_run_combo > save.get("best_combo", 0):
            save["best_combo"] = best_run_combo
    else:
        combo = 0
    ch_index = run["plan"][run["sector"]][run["step"]]
    points = calculate_score(passed, accuracy, elapsed, limit, ch_index)

    run["score"] += points
    save["ch_done" if passed else "ch_failed"] += 1

    best_key = "best " + CHALLENGE_NAMES[ch_index]
    if points > save[best_key]:
        save[best_key] = points
    write_save()

    if passed:
        play_sound(SOUND_OK)
    else:
        play_sound(SOUND_BAD)
        shake_timer = 0.35
        glitch_timer = 0.35

    result_data.update({
        "ok": passed,
        "acc": accuracy,
        "el": elapsed,
        "lim": limit,
        "info": info_text,
        "pts": points,
    })

    state = "RESULT"
    buttons = []

    if passed:
        add_button((WINDOW_WIDTH // 2 - 160, 500, 320, 50), "[ENTER] CONTINUE", after_pass, COLOR_CYAN, pygame.K_RETURN)
    elif run["upgrades"]["retry"] > 0:
        add_button((160, 500, 320, 50), f"[R] SECOND CHANCE ({run['upgrades']['retry']})", use_retry, COLOR_YELLOW, pygame.K_r)
        add_button((520, 500, 320, 50), "[ENTER] LOSE LIFE (-1 ♥)", lose_life, COLOR_RED, pygame.K_RETURN)
    else:
        add_button((WINDOW_WIDTH // 2 - 160, 500, 320, 50), "[ENTER] CONTINUE", lose_life, COLOR_RED, pygame.K_RETURN)


def use_retry():
    run["upgrades"]["retry"] -= 1
    start_challenge(run["overclock"])


def lose_life():
    run["lives"] -= 1
    if run["lives"] <= 0:
        end_run(False)
    else:
        start_challenge(run["overclock"])


def after_pass():
    global upgrade_options
    sector = run["sector"]

    # More boss stages left in this sector?
    if run["step"] + 1 < len(run["plan"][sector]):
        run["step"] += 1
        prepare_sector()
        return

    run["step"] = 0
    if sector == 20:
        end_run(True)
        return

    run["sector"] += 1

    # Upgrade choice every 3 sectors cleared
    if sector % 3 == 0:
        available = [
            k for k, info in UPGRADES.items()
            if run["upgrades"][k] < info[2] and not (k == "life" and run["mode"] == "Hardcore")
        ]
        if available:
            upgrade_options = random.sample(available, min(3, len(available)))
            set_state("UPGRADE")
            return

    # Random anomaly event every 4 sectors cleared
    if sector % 4 == 0:
        if run["lives"] > 1:
            event_data.update({
                "type": "blood",
                "desc": "THE WARDEN: 'Sacrifice 1 Life and I will inject raw data into your core.'",
                "option1": "Sacrifice 1 Life -> +800 Score & Random Upgrade",
                "option2": "Refuse",
            })
        else:
            event_data.update({
                "type": "gamble",
                "desc": "ROGUE SUBROUTINE: '50% chance for +1 Life. 50% chance to lose 500 Score.'",
                "option1": "Execute Subroutine",
                "option2": "Ignore",
            })
        set_state("EVENT")
        return

    prepare_sector()


def apply_upgrade(key):
    run["upgrades"][key] += 1
    if key == "life":
        run["lives"] += 1
    prepare_sector()


def resolve_event(choice):
    if choice == 1:
        if event_data["type"] == "blood":
            run["lives"] -= 1
            run["score"] += 800
            available = [
                k for k, info in UPGRADES.items()
                if run["upgrades"][k] < info[2] and not (k == "life" and run["mode"] == "Hardcore")
            ]
            if available:
                gift = random.choice(available)
                run["upgrades"][gift] += 1
                if gift == "life":
                    run["lives"] += 1
        else:
            if random.random() < 0.5:
                run["lives"] += 1
            else:
                run["score"] = max(0, run["score"] - 500)
    prepare_sector()


def end_run(escaped):
    reached = 20 if escaped else run["sector"]
    prefix = "best_normal" if run["mode"] == "Normal" else "best_hardcore"

    save["escapes" if escaped else "failed_runs"] += 1
    save["highest_sector"] = max(save["highest_sector"], reached)
    save["highest_score"] = max(save["highest_score"], run["score"])
    save["total_score"] += run["score"]

    if (reached, run["score"]) > (save[prefix + "_sector"], save[prefix + "_score"]):
        save[prefix + "_sector"] = reached
        save[prefix + "_score"] = run["score"]

    mode_mult = 1.5 if run["mode"] == "Hardcore" else 1.0
    shards = int(((run["score"] // 40) + reached * 15) * mode_mult) + (500 if escaped else 0)
    save["credits"] += shards
    write_save()

    end_data.update({"win": escaped, "reached": reached, "shards": shards})
    set_state("END")


# ============================================================
# 10. MAIN LOOP & RENDERING
# ============================================================

def render_screen(canvas, now):
    if state == "MENU":
        draw_text(canvas, "O V E R C L O C K", FONT_BIG, COLOR_CYAN, (WINDOW_WIDTH // 2, 105))
        draw_text(canvas, f"ID: {save['active_title']}   |   DATA SHARDS: {save['credits']}", FONT_H2, COLOR_MAGENTA, (WINDOW_WIDTH // 2, 165))

    elif state == "MODE":
        draw_text(canvas, "SELECT A DIFFICULTY", FONT_H1, COLOR_CYAN, (WINDOW_WIDTH // 2, 165))

    elif state == "SHOP":
        draw_text(canvas, f"BLACK MARKET FIRMWARE  |  SHARDS: {save['credits']}", FONT_H1, COLOR_MAGENTA, (WINDOW_WIDTH // 2, 80))

    elif state == "TITLES":
        draw_text(canvas, f"WARDEN TITLES  |  SHARDS: {save['credits']}", FONT_H1, COLOR_CYAN, (WINDOW_WIDTH // 2, 85))

    elif state == "STATS":
        draw_text(canvas, "STATISTICS", FONT_H1, COLOR_YELLOW, (WINDOW_WIDTH // 2, 65))
        rows = [
            ("Data Shards", save["credits"]),
            ("Title", save["active_title"]),
            ("Total Runs", save["total_runs"]),
            ("Escapes", save["escapes"]),
            ("Highest Sector", save["highest_sector"]),
            ("Highest Score", save["highest_score"]),
            ("Best Normal", f"S{save['best_normal_sector']} ({save['best_normal_score']})"),
            ("Best Hardcore", f"S{save['best_hardcore_sector']} ({save['best_hardcore_score']})"),
        ]
        for name in CHALLENGE_NAMES:
            rows.append(("Best " + name, save["best " + name]))

        for i, (label, value) in enumerate(rows):
            x_pos = 110 + (i % 2) * 430
            y_pos = 125 + (i // 2) * 42
            draw_text(canvas, f"{label}: {value}", FONT_BODY, COLOR_TEXT, (x_pos, y_pos), center=False)

    elif state == "ABOUT":
        draw_text(canvas, "ABOUT THE GAME", FONT_H1, COLOR_CYAN, (WINDOW_WIDTH // 2, 80))
        lines = [
            "Clear 20 escalating security sectors to escape the Warden.",
            "Press [O] before a test to OVERCLOCK (-25% time, +50% score).",
            "Sector modifiers twist rules from Sector 3 onward.",
            "Earn Data Shards each run to buy permanent upgrades.",
            "Sectors 5, 10, 15, and 20 are multi-stage BOSS gauntlets.",
        ]
        for i, line in enumerate(lines):
            draw_text(canvas, line, FONT_BODY, COLOR_TEXT, (130, 180 + i * 50), center=False)

    elif state == "INTRO":
        draw_hud(canvas)
        sector = run["sector"]
        ch_index = run["plan"][sector][run["step"]]
        mod_name, mod_desc, _, _, mod_color = MODIFIERS[run["mod"]]

        draw_text(canvas, f"NEXT: {CHALLENGE_NAMES[ch_index].upper()}", FONT_H1, COLOR_CYAN, (WINDOW_WIDTH // 2, 140))
        draw_text(canvas, f"{mod_name} - {mod_desc}", FONT_BODY, mod_color, (WINDOW_WIDTH // 2, 188))
        if sector in BOSSES:
            draw_text(canvas, f"BOSS: {BOSSES[sector][0]}", FONT_H2, COLOR_RED, (WINDOW_WIDTH // 2, 232))

        pygame.draw.rect(canvas, COLOR_PANEL, (140, 280, WINDOW_WIDTH - 280, 165), border_radius=6)
        pygame.draw.rect(canvas, COLOR_MAGENTA, (140, 280, WINDOW_WIDTH - 280, 165), 2, border_radius=6)
        draw_text(canvas, "THE WARDEN:", FONT_H2, COLOR_MAGENTA, (WINDOW_WIDTH // 2, 310))
        draw_wrapped_text(canvas, run["warden_line"], FONT_BODY, COLOR_TEXT, pygame.Rect(170, 345, WINDOW_WIDTH - 340, 90))

    elif state == "CHALLENGE":
        draw_hud(canvas)
        ch_index = run["plan"][run["sector"]][run["step"]]
        draw_text(canvas, CHALLENGE_NAMES[ch_index].upper(), FONT_H1, COLOR_CYAN, (WINDOW_WIDTH // 2, 132))
        show_timer = (run.get("mod") != "BLIND")
        ch_type = challenge["type"]

        if ch_type == "MEM":
            if challenge["phase"] == "SHOW":
                if show_timer:
                    draw_timer_bar(canvas, challenge["mem_duration"] - (now - challenge["start_time"]), challenge["mem_duration"], COLOR_MAGENTA)
                prompt = "MEMORISE (REVERSE ORDER!)" if run["mod"] == "REVERSE" else "MEMORISE IT!"
                draw_text(canvas, prompt, FONT_H2, COLOR_MAGENTA, (WINDOW_WIDTH // 2, 215))
                draw_text(canvas, challenge["show"], FONT_BIG, COLOR_TEXT, (WINDOW_WIDTH // 2, 300))
            else:
                if show_timer:
                    draw_timer_bar(canvas, challenge["limit"] - (now - challenge["start_time"]), challenge["limit"])
                prompt = "TYPE IN REVERSE:" if run["mod"] == "REVERSE" else "TYPE THE SEQUENCE:"
                draw_text(canvas, prompt, FONT_H2, COLOR_TEXT, (WINDOW_WIDTH // 2, 230))
                draw_input_box(canvas, 300)

        elif ch_type == "MATH":
            if show_timer:
                draw_timer_bar(canvas, challenge["limit"] - (now - challenge["start_time"]), challenge["limit"])
            draw_text(canvas, f"QUESTION {challenge['current']}/{challenge['total']} (85% TO PASS)", FONT_BODY, COLOR_YELLOW, (WINDOW_WIDTH // 2, 190))
            draw_text(canvas, f"{challenge['question']} = ?", FONT_BIG, COLOR_TEXT, (WINDOW_WIDTH // 2, 285))
            draw_input_box(canvas, 375)

        elif ch_type == "MATH_OP":
            if show_timer:
                draw_timer_bar(canvas, challenge["limit"] - (now - challenge["start_time"]), challenge["limit"])
            draw_text(canvas, f"ROUND {challenge['current']}/{challenge['total']} (75% TO PASS)", FONT_BODY, COLOR_YELLOW, (WINDOW_WIDTH // 2, 190))
            n0, n1, n2 = challenge["nums"]
            draw_text(canvas, f"{n0}  [ ? ]  {n1}  [ ? ]  {n2}  =  {challenge['target']}", FONT_BIG, COLOR_TEXT, (WINDOW_WIDTH // 2, 285))
            draw_text(canvas, "Type the two operators (e.g. +* or -+) and press ENTER", FONT_BODY, COLOR_CYAN, (WINDOW_WIDTH // 2, 340))
            draw_input_box(canvas, 380)

        elif ch_type == "TYPE":
            if show_timer:
                draw_timer_bar(canvas, challenge["limit"] - (now - challenge["start_time"]), challenge["limit"])
            draw_text(canvas, f"TARGET: {challenge['target_wpm']} WPM | 92% ACCURACY", FONT_BODY, COLOR_YELLOW, (WINDOW_WIDTH // 2, 182))
            pygame.draw.rect(canvas, COLOR_PANEL, (120, 220, WINDOW_WIDTH - 240, 130), border_radius=6)
            pygame.draw.rect(canvas, COLOR_BORDER, (120, 220, WINDOW_WIDTH - 240, 130), 2, border_radius=6)
            draw_wrapped_text(canvas, challenge["display"], FONT_H2, COLOR_TEXT, pygame.Rect(140, 242, WINDOW_WIDTH - 280, 95))
            draw_input_box(canvas, 395, target_phrase=challenge["phrase"])

        elif ch_type == "WORD":
            if show_timer:
                draw_timer_bar(canvas, challenge["limit"] - (now - challenge["start_time"]), challenge["limit"])
            draw_text(canvas, f"WORD {challenge['current']}/{challenge['total']} - SEEN BEFORE?", FONT_BODY, COLOR_YELLOW, (WINDOW_WIDTH // 2, 195))
            draw_text(canvas, apply_signal_noise(challenge["word"]).upper(), FONT_BIG, COLOR_TEXT, (WINDOW_WIDTH // 2, 300))
            seen_rect = pygame.Rect(WINDOW_WIDTH // 2 - 330, 410, 300, 56)
            new_rect = pygame.Rect(WINDOW_WIDTH // 2 + 30, 410, 300, 56)
            challenge["seen_rect"] = seen_rect
            challenge["new_rect"] = new_rect
            pygame.draw.rect(canvas, COLOR_PANEL, seen_rect, border_radius=5)
            pygame.draw.rect(canvas, COLOR_MAGENTA, seen_rect, 2, border_radius=5)
            draw_text(canvas, "[S] SEEN BEFORE", FONT_H2, COLOR_MAGENTA, seen_rect.center)
            pygame.draw.rect(canvas, COLOR_PANEL, new_rect, border_radius=5)
            pygame.draw.rect(canvas, COLOR_CYAN, new_rect, 2, border_radius=5)
            draw_text(canvas, "[N] NEW WORD", FONT_H2, COLOR_CYAN, new_rect.center)

        elif ch_type == "CODE":
            if show_timer:
                draw_timer_bar(canvas, challenge["limit"] - (now - challenge["start_time"]), challenge["limit"])
            digits = challenge["digits"]
            draw_text(canvas, f"CRACK {digits}-DIGIT CODE ({len(challenge['guesses'])}/{challenge['max_guesses']} TRIES)", FONT_BODY, COLOR_YELLOW, (WINDOW_WIDTH // 2, 178))
            cell = 48
            gap = 8
            row_w = digits * cell + (digits - 1) * gap
            sx = (WINDOW_WIDTH - row_w) // 2
            sy = 215
            for r in range(challenge["max_guesses"]):
                for c in range(digits):
                    rect = pygame.Rect(sx + c * (cell + gap), sy + r * (cell + gap), cell, cell)
                    if r < len(challenge["guesses"]):
                        g_str, st = challenge["guesses"][r]
                        col = COLOR_CYAN if st[c] == "G" else (COLOR_YELLOW if st[c] == "Y" else COLOR_PANEL)
                        pygame.draw.rect(canvas, col, rect, border_radius=4)
                        pygame.draw.rect(canvas, COLOR_BORDER, rect, 2, border_radius=4)
                        txt_col = COLOR_BG if st[c] in ("G", "Y") else COLOR_TEXT
                        draw_text(canvas, g_str[c], FONT_H1, txt_col, rect.center)
                    else:
                        pygame.draw.rect(canvas, COLOR_PANEL, rect, border_radius=4)
                        pygame.draw.rect(canvas, COLOR_BORDER, rect, 2, border_radius=4)
            draw_input_box(canvas, sy + challenge["max_guesses"] * (cell + gap) + 14)

        elif ch_type == "GRID":
            grid_size = challenge["size"]
            cell_size = 54 if grid_size <= 5 else 46
            gap = 8
            total_w = grid_size * cell_size + (grid_size - 1) * gap
            start_x = (WINDOW_WIDTH - total_w) // 2
            start_y = 220
            challenge["rects"].clear()

            if challenge["phase"] == "SHOW":
                if show_timer:
                    draw_timer_bar(canvas, challenge["mem_duration"] - (now - challenge["start_time"]), challenge["mem_duration"], COLOR_MAGENTA)
                prompt = "MEMORISE (MIRROR HORIZONTALLY!)" if run["mod"] == "REVERSE" else "MEMORISE LIT NODES!"
                draw_text(canvas, prompt, FONT_H2, COLOR_MAGENTA, (WINDOW_WIDTH // 2, 178))
            else:
                if show_timer:
                    draw_timer_bar(canvas, challenge["limit"] - (now - challenge["start_time"]), challenge["limit"])
                draw_text(canvas, f"CLICK {len(challenge['target'])} NODES THEN PRESS [ENTER]", FONT_H2, COLOR_TEXT, (WINDOW_WIDTH // 2, 178))

            for r in range(grid_size):
                for c in range(grid_size):
                    rect = pygame.Rect(start_x + c * (cell_size + gap), start_y + r * (cell_size + gap), cell_size, cell_size)
                    challenge["rects"][(r, c)] = rect
                    if challenge["phase"] == "SHOW":
                        is_on = (r, c) in challenge["lit"]
                        fill = COLOR_MAGENTA if is_on else COLOR_PANEL
                    else:
                        is_on = (r, c) in challenge["selected"]
                        fill = COLOR_CYAN if is_on else COLOR_PANEL
                    border = COLOR_CYAN if is_on else COLOR_BORDER
                    pygame.draw.rect(canvas, fill, rect, border_radius=5)
                    pygame.draw.rect(canvas, border, rect, 2, border_radius=5)

            if challenge["phase"] == "IN":
                submit_rect = pygame.Rect(WINDOW_WIDTH // 2 - 140, start_y + total_w + 20, 280, 42)
                challenge["submit_rect"] = submit_rect
                pygame.draw.rect(canvas, COLOR_PANEL, submit_rect, border_radius=5)
                pygame.draw.rect(canvas, COLOR_CYAN, submit_rect, 2, border_radius=5)
                draw_text(canvas, "[ENTER] SUBMIT GRID", FONT_BODY, COLOR_CYAN, submit_rect.center)

    elif state == "RESULT":
        draw_hud(canvas)
        title = "SUCCESS" if result_data["ok"] else "FAILED"
        color = COLOR_CYAN if result_data["ok"] else COLOR_RED
        draw_text(canvas, title, FONT_BIG, color, (WINDOW_WIDTH // 2, 165))
        draw_text(canvas, f"Accuracy: {result_data['acc'] * 100:.0f}%  |  Time: {result_data['el']:.1f}s / {result_data['lim']:.1f}s", FONT_H2, COLOR_TEXT, (WINDOW_WIDTH // 2, 240))
        draw_text(canvas, result_data["info"], FONT_BODY, COLOR_YELLOW, (WINDOW_WIDTH // 2, 295))
        draw_text(canvas, f"Points: +{result_data['pts']}", FONT_H1, color, (WINDOW_WIDTH // 2, 355))

    elif state == "UPGRADE":
        draw_hud(canvas)
        draw_text(canvas, f"SECTOR {run['sector'] - 1:02d} CLEARED - CHOOSE AN UPGRADE", FONT_H1, COLOR_CYAN, (WINDOW_WIDTH // 2, 165))

    elif state == "EVENT":
        draw_hud(canvas)
        draw_text(canvas, "ANOMALY DETECTED", FONT_H1, COLOR_MAGENTA, (WINDOW_WIDTH // 2, 165))
        draw_wrapped_text(canvas, event_data["desc"], FONT_H2, COLOR_TEXT, pygame.Rect(150, 225, WINDOW_WIDTH - 300, 90))

    elif state == "END":
        title = "YOU ESCAPED" if end_data["win"] else "GLITCH PATCHED"
        color = COLOR_CYAN if end_data["win"] else COLOR_RED
        draw_text(canvas, title, FONT_BIG, color, (WINDOW_WIDTH // 2, 145))
        draw_text(canvas, f"Mode: {run['mode']}  |  Sector Reached: {end_data['reached']}/20", FONT_H2, COLOR_TEXT, (WINDOW_WIDTH // 2, 235))
        draw_text(canvas, f"Final Score: {run['score']}", FONT_H1, COLOR_CYAN, (WINDOW_WIDTH // 2, 300))
        draw_text(canvas, f"Data Shards Earned: +{end_data['shards']} (Total: {save['credits']})", FONT_H2, COLOR_MAGENTA, (WINDOW_WIDTH // 2, 365))


def main():
    global shake_timer, typed_text, paused, muted
    set_state("MENU")
    running = True

    while running:
        dt = clock.tick(60) / 1000.0
        update_display_rect()

        if shake_timer > 0:
            shake_timer = max(0.0, shake_timer - dt)

        now = time.perf_counter()

        # Check challenge phase transitions and timeouts (only when not paused)
        if not paused and state == "CHALLENGE":
            ch_type = challenge["type"]
            if ch_type in ("MEM", "GRID"):
                if challenge["phase"] == "SHOW" and now - challenge["start_time"] >= challenge["mem_duration"]:
                    challenge["phase"] = "IN"
                    challenge["start_time"] = now
                    typed_text = ""
                elif challenge["phase"] == "IN" and now - challenge["start_time"] >= challenge["limit"]:
                    finish_attempt(False, 0.0, challenge["limit"], challenge["limit"], "OUT OF TIME!")
            else:
                if now - challenge["start_time"] >= challenge["limit"]:
                    finish_attempt(False, 0.0, challenge["limit"], challenge["limit"], "OUT OF TIME!")

        # Handle input events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = to_game_mouse_pos(event.pos)
                if pos is None:
                    continue

                # Top-right Mute & Pause buttons
                mute_rect = pygame.Rect(WINDOW_WIDTH - 190, 12, 85, 40)
                pause_rect = pygame.Rect(WINDOW_WIDTH - 98, 12, 86, 40)
                if mute_rect.collidepoint(pos):
                    toggle_mute()
                    continue
                if pause_rect.collidepoint(pos) and state != "MENU":
                    paused = not paused
                    continue

                if paused:
                    if pause_buttons:
                        for p_rect, p_cb in pause_buttons:
                            if p_rect.collidepoint(pos):
                                p_cb()
                                break
                    continue

                if state == "CHALLENGE" and challenge["type"] == "WORD":
                    if "seen_rect" in challenge and challenge["seen_rect"].collidepoint(pos):
                        answer_word(True)
                        continue
                    if "new_rect" in challenge and challenge["new_rect"].collidepoint(pos):
                        answer_word(False)
                        continue

                if state == "CHALLENGE" and challenge["type"] == "GRID" and challenge["phase"] == "IN":
                    if "submit_rect" in challenge and challenge["submit_rect"].collidepoint(pos):
                        submit_challenge()
                    for coord, rect in challenge["rects"].items():
                        if rect.collidepoint(pos):
                            if coord in challenge["selected"]:
                                challenge["selected"].remove(coord)
                            else:
                                challenge["selected"].add(coord)
                            play_sound(SOUND_KEY)

                for btn in buttons:
                    if btn["rect"].collidepoint(pos):
                        play_sound(SOUND_KEY)
                        btn["callback"]()
                        break

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    toggle_fullscreen()
                    continue
                if event.key == pygame.K_m:
                    toggle_mute()
                    continue
                if event.key == pygame.K_ESCAPE and state != "MENU":
                    paused = not paused
                    continue
                if paused:
                    if event.key == pygame.K_RETURN:
                        paused = False
                    continue

                button_hit = False
                for btn in buttons:
                    if btn["hotkey"] is not None and event.key == btn["hotkey"]:
                        play_sound(SOUND_KEY)
                        btn["callback"]()
                        button_hit = True
                        break

                if not button_hit and state == "CHALLENGE":
                    ch_type = challenge["type"]
                    if ch_type == "WORD":
                        if event.key == pygame.K_s:
                            answer_word(True)
                        elif event.key == pygame.K_n:
                            answer_word(False)
                    elif not (ch_type in ("MEM", "GRID") and challenge["phase"] == "SHOW"):
                        if event.key == pygame.K_RETURN:
                            submit_challenge()
                        elif event.key == pygame.K_BACKSPACE:
                            typed_text = typed_text[:-1]
                            play_sound(SOUND_KEY)
                        elif event.unicode and event.unicode.isprintable():
                            typed_text += event.unicode
                            play_sound(SOUND_KEY)

        # Render frame
        canvas = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        draw_background(canvas, dt)
        render_screen(canvas, now)

        mouse_pos = to_game_mouse_pos(pygame.mouse.get_pos())
        for btn in buttons:
            is_hovered = mouse_pos is not None and btn["rect"].collidepoint(mouse_pos)
            fill_color = (26, 32, 68) if is_hovered else COLOR_PANEL
            border_color = btn["color"] if is_hovered else COLOR_BORDER
            text_color = btn["color"] if is_hovered else COLOR_TEXT
            pygame.draw.rect(canvas, fill_color, btn["rect"], border_radius=5)
            pygame.draw.rect(canvas, border_color, btn["rect"], 2, border_radius=5)
            draw_text(canvas, btn["label"], FONT_BODY, text_color, btn["rect"].center)

        # Draw top-right Mute & Pause buttons
        mute_rect = pygame.Rect(WINDOW_WIDTH - 190, 12, 85, 40)
        pause_rect = pygame.Rect(WINDOW_WIDTH - 98, 12, 86, 40)
        pygame.draw.rect(canvas, COLOR_PANEL, mute_rect, border_radius=4)
        pygame.draw.rect(canvas, COLOR_YELLOW if muted else COLOR_BORDER, mute_rect, 2, border_radius=4)
        draw_text(canvas, "MUTED" if muted else "[M] MUTE", FONT_SMALL, COLOR_YELLOW if muted else COLOR_TEXT, mute_rect.center)

        if state != "MENU":
            pygame.draw.rect(canvas, COLOR_PANEL, pause_rect, border_radius=4)
            pygame.draw.rect(canvas, COLOR_CYAN if paused else COLOR_BORDER, pause_rect, 2, border_radius=4)
            draw_text(canvas, "RESUME" if paused else "[ESC]", FONT_SMALL, COLOR_CYAN if paused else COLOR_TEXT, pause_rect.center)

        # Pause overlay
        pause_buttons.clear()
        if paused:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            overlay.fill((6, 8, 18, 200))
            canvas.blit(overlay, (0, 0))
            draw_text(canvas, "PAUSED", FONT_BIG, COLOR_CYAN, (WINDOW_WIDTH // 2, 200))
            r_resume = pygame.Rect(WINDOW_WIDTH // 2 - 170, 290, 340, 52)
            r_menu = pygame.Rect(WINDOW_WIDTH // 2 - 170, 360, 340, 52)
            def do_resume():
                global paused
                paused = False
            def do_quit_run():
                global paused
                paused = False
                set_state("MENU")
            pause_buttons.extend([(r_resume, do_resume), (r_menu, do_quit_run)])
            pygame.draw.rect(canvas, COLOR_PANEL, r_resume, border_radius=5)
            pygame.draw.rect(canvas, COLOR_CYAN, r_resume, 2, border_radius=5)
            draw_text(canvas, "[ENTER] RESUME", FONT_BODY, COLOR_CYAN, r_resume.center)
            pygame.draw.rect(canvas, COLOR_PANEL, r_menu, border_radius=5)
            pygame.draw.rect(canvas, COLOR_RED, r_menu, 2, border_radius=5)
            draw_text(canvas, "QUIT TO MENU", FONT_BODY, COLOR_RED, r_menu.center)

        canvas.blit(scanlines_surface, (0, 0))

        shake_x = random.randint(-8, 8) if shake_timer > 0 else 0
        shake_y = random.randint(-8, 8) if shake_timer > 0 else 0

        screen.fill((0, 0, 0))
        scaled_canvas = pygame.transform.smoothscale(canvas, display_rect.size)
        blit_x = display_rect.x + int(shake_x * scale_factor)
        blit_y = display_rect.y + int(shake_y * scale_factor)
        screen.blit(scaled_canvas, (blit_x, blit_y))
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()