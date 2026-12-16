import pygame
from logic.items import load_items

# textele cand nu ai ce trebuie si obiectul nu are text_blocat in tiled
TEXT_BLOCAT = {
    "door": "Usa e incuiata.",
    "puzzle": "Nu pot face nimic aici inca.",
}


class Interactable:
    # un obiect din layerul Interactiuni din tiled
    def __init__(self, data):
        self.data = data
        self.id = data.get("id")
        self.tip = data.get("tip")
        self.rect = data["rect"]

    def visible(self, state):
        # obiectele ridicate dispar, iar cele cu vizibil_daca apar doar cand e adevarata conditia
        if state.has_flag(f"luat_{self.id}"):
            return False
        return state.check(self.data.get("vizibil_daca"))

    def interact(self, state):
        # schimba starea jocului si intoarce textul de afisat
        necesita = self.data.get("necesita")
        if necesita and not state.check(necesita):
            return self.data.get("text_blocat") or TEXT_BLOCAT.get(self.tip, "Nu se intampla nimic.")

        if self.tip == "pickup":
            item_id = self.data.get("item")
            if not state.inventory.add(item_id):
                return "Nu mai am loc in inventar."
            state.set_flag(f"luat_{self.id}")

        consuma = self.data.get("consuma")
        if consuma:
            state.inventory.remove(consuma)
        if self.data.get("seteaza_flag"):
            state.set_flag(self.data["seteaza_flag"])

        if self.data.get("text"):
            return self.data["text"]
        if self.tip == "pickup":
            item = load_items().get(self.data.get("item"))
            return f"Am luat {item.nume if item else self.data.get('item')}."
        if self.tip == "door":
            return "Usa s-a deschis."
        return "Nimic interesant."

    def draw(self, surface, offset):
        # deocamdata doar obiectele de test au culoare, cele din tiled se vad din tile uri
        color = self.data.get("culoare")
        if color:
            pygame.draw.rect(surface, color, self.rect.move(-offset[0], -offset[1]))
