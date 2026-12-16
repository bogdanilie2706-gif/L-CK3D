from pathlib import Path

# setari generale pt fereastra
width = 800
height = 600
fps = 120
player_speed = 150
sprint_multiplier = 1.5
MAX_DT = 0.05

FULLSCREEN = False # se schimba cu p in joc

# zoom si camera
ZOOM_DEFAULT = 2.0
ZOOM_MIN = 1.0
ZOOM_MAX = 4.0
ZOOM_STEP = 1.1
CAMERA_SMOOTH = 8 # cat de repede vine camera dupa player

# harta
TILE_SIZE = 32
START_MAP = "cabana" # daca nu exista cabana.tmx in maps se face o podea goala
START_SPAWN = "spawn_start"
PLAYER_HITBOX = (24, 12) # doar picioarele se lovesc de pereti

# cai catre resurse relative la folderul proiectului
BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
MAPS_DIR = ASSETS_DIR / "maps"
SPRITES_DIR = ASSETS_DIR / "sprites"
UI_DIR = ASSETS_DIR / "ui"
DATA_DIR = BASE_DIR / "data"
