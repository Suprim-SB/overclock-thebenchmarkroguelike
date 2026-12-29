import os
import pygame 
import random
BG = (16, 18, 26)
PANEL = (26, 30, 42)
BORDER = (70, 82, 110)
TEXT = (235, 240, 250)
MUTED = (145, 155, 175)
ACCENT = (0, 210, 190)
ACCENTHOVER = (40, 240, 220)
BAD = (235, 85, 95)
#to load the Music
MusicPath = os.path.join("audio", "music.wav")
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
        Fill = (38, 46, 64)
        Border = ACCENTHOVER
        TextColor = TEXT
    else:
        Fill = PANEL 
        Border = BORDER
        TextColor = TEXT
    pygame.draw.rect(screen, Fill, rect, border_radius=8)
    pygame.draw.rect(screen, Border, rect, width=2, border_radius=8)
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


