import os, pygame 
BG = (16, 18, 26)
PANEL = (26, 30, 42)
BORDER = (70, 82, 110)
TEXT = (235, 240, 250)
MUTED = (145, 155, 175)
ACCENT = (0, 210, 190)
ACCENTHOVER = (40, 240, 220)
BAD = (235, 85, 95)

MusicPath = os.path.join("assets", "music.mp3")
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
            