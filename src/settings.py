from pathlib import Path

# setari generale pt fereastra
width = 800
height = 600
fps = 120
player_speed = 150
sprint_multiplier = 1.5
MAX_DT = 0.05

FULLSCREEN = False

# cai catre resurse relative la folderul proiectului
BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
MAPS_DIR = ASSETS_DIR / "maps"
SPRITES_DIR = ASSETS_DIR / "sprites"
UI_DIR = ASSETS_DIR / "ui"
DATA_DIR = BASE_DIR / "data"
