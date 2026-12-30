import os, pygame, random, math, array, sys
FOLDER = os.path.dirname(os.path.abspath(__file__))
BG = (176, 165, 144)
PANEL = (218, 207, 182)
BORDER = (42, 39, 35)
TEXT = (26, 24, 22)
MUTED = (96, 90, 80)
ACCENT = (34, 118, 108)
ACCENTHOVER = (22, 88, 80)
BAD = (176,42, 46)
#to load the Music (Music by DavidKBD)
MusicPath = os.path.join("audio", "music.ogg")
MusicReady = False 
MusicMuted = False 

def init_music(path=MusicPath, volume = 0.45):
    global MusicReady
    if not os.path.exists(path):
        MusicReady = False 
        return False 
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(volume)
        MusicReady = True 
        return True
    except pygame.error:
        MusicReady = False
        return False 

def start_music():
    if MusicReady and not MusicMuted:
        if not pygame.mixer.music.get_busy():
            pygame.mixer.music.play(-1)
    
def toggle_music():
    global MusicMuted
    MusicMuted = not MusicMuted

    if not MusicReady:
        return MusicMuted
    if MusicMuted:
        pygame.mixer.music.pause()
    else:
        pygame.mixer.music.unpause()

    return MusicMuted
#helper functions for text
def make_fonts():
    return {
        "gamename": pygame.font.Font(os.path.join(FOLDER, "font", "newfont.ttf"), 100),
        "title": pygame.font.SysFont("consolas", 48, bold = True),
        "head": pygame.font.SysFont("consolas", 28, bold = True),
        "body": pygame.font.SysFont("consolas", 22),
        "small": pygame.font.SysFont("consolas", 18),
    }

def draw_text(screen, text, font, color, center=None, topleft=None):
    surf = font.render(text, True, color)
    rect = surf.get_rect()
    if center is not None:
        rect.center = center
    elif topleft is not None:
        rect.topleft = topleft
    
    screen.blit(surf, rect)
    return rect
#helper function for buttons
def draw_button(screen, rect, label, font, mouse_pos, active=False, disabled=False):
    Hovered = rect.collidepoint(mouse_pos) and not disabled
    if disabled:
        Fill = (35, 38, 48)
        Border = (55, 60, 75)
        TextColor = (100, 105, 120)
    elif active:
        Fill = (20, 75, 70)
        Border = ACCENT
        TextColor = ACCENT
    elif Hovered:
        Fill = (232, 223, 200)
        Border = ACCENTHOVER
        TextColor = TEXT
    else:
        Fill = PANEL 
        Border = BORDER
        TextColor = TEXT
    pygame.draw.rect(screen, Fill, rect, border_radius=0)
    pygame.draw.rect(screen, Border, rect, width=2, border_radius=0)
    draw_text(screen, label, font, TextColor, center=rect.center)
    return rect 

def draw_menu(screen, fonts, mouse_pos, title = "OVERCLOCK", subtitle = "THE BENCHMARK ROGUELIKE", buttons=None):
    screen.fill(BG)
    Width = screen.get_width()
    draw_text(screen, title, fonts["title"], ACCENT, center=(Width // 2, 130))
    draw_text(screen, subtitle, fonts["small"], MUTED, center = (Width // 2, 180))
    Rects = []
    for item in (buttons or []):
        if len(item) == 3:
            label, rect, disabled = item
        else:
            label, rect = item 
            disabled = False 
        Rects.append(
            draw_button(screen, rect, label, fonts["body"], mouse_pos, disabled=disabled)
        )
    return Rects
#extra effects like the text rain and crt
def make_crt(width, height):
    overlay = pygame.Surface((width, height), pygame.SRCALPHA)
    for y in range(0, height, 3):
        pygame.draw.line(overlay, (0, 0, 0, 24), (0, y), (width, y))
    for i in range(30):
        alpha = int(55 * (1-i/30))
        rect = pygame.Rect(i, i, width - i * 2, height -i * 2)
        pygame.draw.rect(overlay, (0, 0, 0, alpha), rect, 1)
    return overlay
Rain = []
def make_text_rain(width, height):
    Rain.clear()
    for i in range(50):
        Rain.append([
            random.randint(0, width),
            random.randint(-height, 0),
            random.randint(1, 3)
        ])
def draw_text_rain(screen, font, width, height):
    for Drop in Rain:
        x, y, speed = Drop 
        Letter = random.choice("0123456789ABCDEFGHIJKLMNOPQRSTUVXYZ")
        Text = font.render(Letter, True, (0, 210, 190))
        screen.blit(Text, (x,y))
        Drop[1] += speed 
        if Drop[1] > height:
            Drop[0] = random.randint(0, width)
            Drop[1] = random.randint(-100, -10)

def make_sound(notes):
    if not pygame.mixer.get_init():
        return None 
    rate, size, channels = pygame.mixer.get_init()
    samples = array.array("h")
    for frequency, seconds in notes:
        count = int(rate * seconds)
        for i in range(count):
            fade = 1 - i / count 
            value = int(math.sin(2 * math.pi * frequency * i / rate) * fade * 9000)
            for channel in range(channels):
                samples.append(value)
    return pygame.mixer.Sound(buffer=samples.tobytes())