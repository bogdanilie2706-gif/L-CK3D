import pygame
import pytmx
from settings import *
from logic.game_state import GameState
from world.interactable import Interactable
from world.mechanics import HiddenZone, draw_sparkle

# layerele din tiled in ordinea in care se deseneaza
BELOW_LAYERS = ("Podea", "Pereti", "Decor", "Urme")
OPTIONAL_LAYERS = ("Urme",) # nu scriem nimic in consola daca lipsesc
SORTED_LAYER = "Obiecte" # se deseneaza impreuna cu playerul, sortat pe y
SHELF_PREFIX = "Raft" # tot sortate, dar pe layere separate ca sa se poata suprapune, ex Raft1
ABOVE_LAYERS = ("Deasupra",)
COVER_PREFIX = "Acoperis" # ce se vede peste camerele ascunse pana se deschid, ex zapada
STATE_PREFIX = "Stare_" # layere care apar sau dispar dupa vizibil_daca, ex Stare_biblioteca
KNOWN_TYPES = {"inspect", "pickup", "door", "puzzle"}

EMPTY_FLOOR_TILES = (40, 25)


class Level:
    def __init__(self, map_name):
        self.name = map_name
        self.tile_size = TILE_SIZE
        self.properties = {}
        self.colliders = [] # (rect, vizibil_daca sau None)
        self.interactables_data = []
        self.spawns = {}
        self.object_tiles = [] # (imagine, pozitie, y dupa care sortam, vizibil_daca sau None)
        self.hidden_zones = [] # camere care nu se vad pana nu se deschide usa

        path = MAPS_DIR / f"{map_name}.tmx"
        if path.exists():
            self._load_tmx(path)
        else:
            print(f"[level] nu exista {path.name}, folosesc o podea goala")
            self._make_empty_floor()

        self.interactables = [Interactable(d) for d in self.interactables_data]

        # marginile hartii sunt si ele pereti
        w, h = self.size
        self.border = [pygame.Rect(-32, -32, w + 64, 32), pygame.Rect(-32, h, w + 64, 32),
                       pygame.Rect(-32, 0, 32, h), pygame.Rect(w, 0, 32, h)]

    def _load_tmx(self, path):
        # load_pygame merge doar dupa set_mode
        self.tmx = pytmx.load_pygame(str(path))
        self.tile_size = self.tmx.tilewidth
        self.size = (self.tmx.width * self.tmx.tilewidth, self.tmx.height * self.tmx.tileheight)
        self.rect = pygame.Rect(0, 0, *self.size)
        self.properties = dict(self.tmx.properties)
        self.below = self._render_layers(BELOW_LAYERS, transparent=False)
        self.above = self._render_layers(ABOVE_LAYERS, transparent=True)
        self._load_object_tiles()
        self._load_objects()

    def _make_empty_floor(self):
        # podea temporara pana facem harta in tiled
        # in dreapta e camera ascunsa, despartita de un perete cu o usa
        cols, rows = EMPTY_FLOOR_TILES
        t = self.tile_size
        self.size = (cols * t, rows * t)
        self.rect = pygame.Rect(0, 0, *self.size)
        self.below = pygame.Surface(self.size)
        perete_x = cols - 11
        usa_y = rows // 2 - 1
        for y in range(rows):
            for x in range(cols):
                if x == perete_x and y in (usa_y, usa_y + 1):
                    culoare = (120, 88, 60) # podeaua de sub usa
                elif x == perete_x:
                    culoare = (45, 35, 30)
                elif x > perete_x:
                    culoare = ((70, 72, 80), (80, 82, 92))[(x + y) % 2]
                else:
                    culoare = ((92, 64, 44), (104, 74, 52))[(x + y) % 2]
                pygame.draw.rect(self.below, culoare, (x * t, y * t, t, t))
        self.above = pygame.Surface(self.size, pygame.SRCALPHA)
        self.spawns["spawn_start"] = self.rect.center

        # peretele are o gaura de 2 tile uri unde e usa
        self.colliders.append((pygame.Rect(perete_x * t, 0, t, usa_y * t), None))
        self.colliders.append((pygame.Rect(perete_x * t, (usa_y + 2) * t, t, (rows - usa_y - 2) * t), None))
        usa = pygame.Rect(perete_x * t, usa_y * t, t, 2 * t)
        self.colliders.append((usa, "!flag:usa_test_deschisa"))
        self.hidden_zones.append(HiddenZone(pygame.Rect((perete_x + 1) * t, 0, (cols - perete_x - 1) * t, rows * t),
                                            "!flag:usa_test_deschisa"))
        self._add_test_objects(usa)

    def _add_test_objects(self, usa):
        # obiecte de test pt interactiuni, le scoatem cand avem harta
        # e intuneric pana aprinzi lumina, gasesti switcherul, pornesti radioul si abia dupa se deschide usa
        cx, cy = self.rect.center
        self.properties["intuneric"] = "!flag:lumina_aprinsa"
        obiecte = [
            {"id": "usa_test", "tip": "door", "culoare": (110, 70, 40), "rect": usa,
             "necesita": "flag:radio_pornit", "seteaza_flag": "usa_test_deschisa",
             "vizibil_daca": "!flag:usa_test_deschisa"},
            {"id": "seif", "tip": "inspect", "culoare": (150, 150, 160),
             "rect": pygame.Rect(self.rect.right - 140, cy - 40, 40, 40), "solid": True,
             "text": "Un seif mic in camera ascunsa. Aici o sa fie un puzzle."},
            {"id": "intrerupator", "tip": "inspect", "culoare": (230, 230, 200),
             "rect": pygame.Rect(cx - 40, cy - 70, 16, 16), "seteaza_flag": "lumina_aprinsa",
             "text": "Am aprins lumina."},
            {"id": "semineu", "tip": "inspect", "culoare": (150, 60, 40),
             "rect": pygame.Rect(cx - 200, cy - 160, 64, 48),
             "text": "Focul inca arde. Cineva a fost aici de curand.", "solid": True},
            {"id": "brad", "tip": "inspect", "culoare": (40, 110, 60),
             "rect": pygame.Rect(cx + 40, cy - 150, 40, 90),
             "text": "Un brad mare. Poti sa treci prin spatele lui.", "solid": True},
            {"id": "switcher", "tip": "pickup", "item": "switcher_radio", "culoare": (220, 200, 80),
             "rect": pygame.Rect(cx + 120, cy + 60, 16, 16)},
            {"id": "radio", "tip": "puzzle", "culoare": (90, 90, 110),
             "rect": pygame.Rect(cx - 260, cy + 80, 32, 32), "solid": True,
             "necesita": "item:switcher_radio", "seteaza_flag": "radio_pornit",
             "text_blocat": "Un radio vechi. Ii lipseste ceva ca sa porneasca.",
             "text": "Radioul porneste si canta un colind. Undeva s-a auzit un clic."},
        ]
        for d in obiecte:
            self.interactables_data.append(d)
            if d.pop("solid", False):
                # doar partea de jos e solida, ca sa poti trece prin spatele obiectului
                r = d["rect"].copy()
                r.height = min(r.height, 16)
                r.bottom = d["rect"].bottom
                self.colliders.append((r, d.get("vizibil_daca")))

    def _render_layers(self, names, transparent):
        # desenam layerele o singura data pe o suprafata mare ca sa nu le refacem in fiecare frame
        flags = pygame.SRCALPHA if transparent else 0
        surf = pygame.Surface(self.size, flags)
        if not transparent:
            surf.fill((0, 0, 0))
        tw, th = self.tmx.tilewidth, self.tmx.tileheight
        for name in names:
            layer = self._layer(name, name in OPTIONAL_LAYERS)
            if layer is None or not isinstance(layer, pytmx.TiledTileLayer):
                continue
            for x, y, image in layer.tiles():
                surf.blit(image, (x * tw, y * th))
        return surf

    def _load_object_tiles(self):
        # tile urile din Obiecte se sorteaza dupa baza obiectului din care fac parte
        # adica dupa ultimul tile de sub ele pe aceeasi coloana, ca un brad sa fie sortat tot dupa trunchi
        baze = {} # pe ce rand se termina obiectul din fiecare casuta
        layer = self._layer(SORTED_LAYER)
        if isinstance(layer, pytmx.TiledTileLayer):
            baze = self._add_sorted_tiles(layer, None, {})

        for layer in self.tmx.layers:
            if not isinstance(layer, pytmx.TiledTileLayer):
                continue
            if layer.name.startswith(SHELF_PREFIX):
                self._add_sorted_tiles(layer, None, {})
                continue
            if not layer.name.startswith(STATE_PREFIX):
                continue
            where = f"{self.name}: layerul '{layer.name}'"
            cond = layer.properties.get("vizibil_daca")
            if not cond:
                print(f"[level] {where} nu are vizibil_daca, se vede tot timpul")
            self._add_sorted_tiles(layer, self._conditie(cond, where), baze)

    def _acelasi_obiect(self, layer, x, y):
        # tile ul de dedesubt e din acelasi obiect doar daca e tot sub el si in tileset
        # altfel un cadou pus langa brad ar fi luat ca parte din brad
        sus, jos = (self.tmx.tiledgidmap[layer.data[r][x]] for r in (y, y + 1))
        return jos == sus + self.tmx.get_tileset_from_gid(layer.data[y][x]).columns

    def _add_sorted_tiles(self, layer, cond, sub):
        # sub sunt obiectele de dedesubt, ca poza de pe birou sa fie desenata peste birou
        tw, th = self.tmx.tilewidth, self.tmx.tileheight
        ocupat = {(x, y) for x, y, _ in layer.tiles()}
        baze = {}
        for x, y, image in layer.tiles():
            jos = y
            while (x, jos + 1) in ocupat and self._acelasi_obiect(layer, x, jos):
                jos += 1
            jos = max(jos, sub.get((x, y), jos))
            baze[(x, y)] = jos
            self.object_tiles.append((image, (x * tw, y * th), (jos + 1) * th, cond))
        return baze

    def _layer(self, name, optional=False):
        try:
            return self.tmx.get_layer_by_name(name)
        except ValueError:
            if not optional:
                print(f"[level] {self.name}: lipseste layerul '{name}'")
            return None

    def _objects(self, name, optional=False):
        layer = self._layer(name, optional)
        return list(layer) if isinstance(layer, pytmx.TiledObjectGroup) else []

    def _conditie(self, cond, where):
        # o conditie scrisa gresit in tiled nu trebuie sa opreasca jocul, o ignoram si scriem in consola
        if not cond:
            return None
        try:
            GameState().check(cond)
            return cond
        except ValueError as e:
            print(f"[level] {where}: {e}")
            return None

    def _load_objects(self):
        for obj in self._objects("Coliziuni"):
            r = pygame.Rect(round(obj.x), round(obj.y), round(obj.width), round(obj.height))
            where = f"{self.name}: coliziunea de la ({obj.x:.0f}, {obj.y:.0f})"
            self.colliders.append((r, self._conditie(obj.properties.get("vizibil_daca"), where)))

        for obj in self._objects("Interactiuni"):
            data = dict(obj.properties)
            data["id"] = obj.name # id ul e in campul Name din tiled pt ca pytmx nu accepta proprietatea id
            data["rect"] = pygame.Rect(round(obj.x), round(obj.y), round(obj.width), round(obj.height))
            where = f"{self.name}: obiectul de la ({obj.x:.0f}, {obj.y:.0f})"
            for cheie in ("vizibil_daca", "necesita"):
                data[cheie] = self._conditie(data.get(cheie), where)
            if not obj.name:
                print(f"[level] {where} nu are nume")
            if data.get("tip") not in KNOWN_TYPES:
                print(f"[level] {where} are tip necunoscut: {data.get('tip')!r}")
            self.interactables_data.append(data)

        for obj in self._objects("Spawn"):
            self.spawns[obj.name] = (obj.x, obj.y)

        # layerul Ascunse nu e obligatoriu, il au doar hartile cu camere ascunse
        ascunse = self._objects("Ascunse", optional=True)
        acoperis = None
        if ascunse:
            nume = [la.name for la in self.tmx.layers if la.name.startswith(COVER_PREFIX)]
            acoperis = self._render_layers(nume, transparent=False)
        for obj in ascunse:
            r = pygame.Rect(round(obj.x), round(obj.y), round(obj.width), round(obj.height))
            where = f"{self.name}: zona ascunsa de la ({obj.x:.0f}, {obj.y:.0f})"
            cond = self._conditie(obj.properties.get("ascuns_daca"), where)
            if cond:
                self.hidden_zones.append(HiddenZone(r, cond, acoperis=acoperis))
            else:
                print(f"[level] {where} nu are ascuns_daca")

    def active_colliders(self, state=None):
        # peretii cu vizibil_daca conteaza doar cat timp conditia e adevarata
        out = list(self.border)
        for r, cond in self.colliders:
            if cond is None or state is None or state.check(cond):
                out.append(r)
        return out

    def is_dark(self, state):
        # proprietatea intuneric din tiled e conditia cat timp camera e intunecata
        cond = self.properties.get("intuneric")
        return bool(cond) and state.check(cond)

    def spawn(self, name):
        if name in self.spawns:
            return self.spawns[name]
        print(f"[level] {self.name}: nu exista spawn ul '{name}', folosesc centrul hartii")
        return self.rect.center

    def interactable_in_front(self, player, state):
        # o zona mica in fata picioarelor, in directia in care se uita playerul
        zona = pygame.Rect(0, 0, 28, 28)
        zona.center = (player.hitbox.centerx + player.facing.x * 20,
                       player.hitbox.centery + player.facing.y * 20)
        gasite = [o for o in self.interactables if o.visible(state) and o.rect.colliderect(zona)]
        if not gasite:
            return None
        # daca sunt mai multe il luam pe cel mai apropiat
        return min(gasite, key=lambda o: pygame.Vector2(o.rect.center).distance_to(zona.center))

    def draw_below(self, surface, offset):
        surface.blit(self.below, (-offset[0], -offset[1]))

    def draw_sorted(self, surface, offset, state, player):
        # tot ce poate fi in fata sau in spatele playerului, desenat de sus in jos
        de_desenat = [(y, "tile", (img, pos)) for img, pos, y, cond in self.object_tiles
                      if cond is None or state.check(cond)]
        de_desenat += [(o.rect.bottom, "obiect", o) for o in self.interactables if o.visible(state)]
        de_desenat.append((player.rect.bottom, "player", player))
        de_desenat.sort(key=lambda d: d[0])

        ox, oy = offset
        for _, fel, lucru in de_desenat:
            if fel == "tile":
                img, (x, y) = lucru
                surface.blit(img, (x - ox, y - oy))
            else:
                lucru.draw(surface, offset)

    def draw_above(self, surface, offset):
        surface.blit(self.above, (-offset[0], -offset[1]))

    def draw_sparkles(self, surface, offset, state, timp):
        # sclipesc doar obiectele pe care le poti lua si nu le ai luat inca
        for o in self.interactables:
            if o.tip == "pickup" and o.visible(state):
                # sclipirea depinde de locul din harta, altfel s ar schimba cand se misca camera
                draw_sparkle(surface, o.rect.center, offset, timp)

    def update(self, dt, state):
        for z in self.hidden_zones:
            z.update(dt, state)

    def draw_hidden(self, surface, offset):
        for z in self.hidden_zones:
            z.draw(surface, offset)

    def draw_debug(self, surface, offset, font, state=None):
        # pt F3, rosu sunt peretii, albastru obiectele si roz spawn urile
        ox, oy = offset
        active = set(map(tuple, self.active_colliders(state)))
        for r, cond in self.colliders:
            color = (255, 60, 60) if tuple(r) in active else (120, 60, 60)
            pygame.draw.rect(surface, color, r.move(-ox, -oy), 1)
        for d in self.interactables_data:
            r = d["rect"].move(-ox, -oy)
            pygame.draw.rect(surface, (60, 140, 255), r, 1)
            surface.blit(font.render(str(d.get("id") or "?"), True, (60, 140, 255)), (r.x, r.bottom + 1))
        for name, (x, y) in self.spawns.items():
            p = (round(x - ox), round(y - oy))
            pygame.draw.circle(surface, (255, 100, 200), p, 3)
            surface.blit(font.render(name, True, (255, 100, 200)), (p[0] + 5, p[1] - 6))
