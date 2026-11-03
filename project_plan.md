# Plan Proiect: Escape Room 2D

## Viziunea de Ansamblu
Un joc 2D top-down în care jucătorul este blocat într-o cameră. Harta este realizată în Tiled. Jucătorul se plimbă (WASD) și interacționează cu obiecte. La interacțiune, se deschide un meniu de tip overlay (asemănător cu inventarul din Minecraft) unde se afișează o imagine de detaliu a obiectului, text/indicii și posibilitatea de a colecta sau folosi un obiect. 

## Arhitectura de Bază (Faze de Dezvoltare)
1. **Faza 1: Fundația și Harta** 
   - Fereastra de joc (Game Loop).
   - Încărcarea hărții `.tmx` făcută în Tiled.
2. **Faza 2: Jucătorul și Coliziunile**
   - Clasa `Player` cu mișcare WASD.
   - Restricționarea mișcării pe baza pereților din Tiled.
3. **Faza 3: Sistemul de Interacțiune și Overlay-ul**
   - Detectarea apropierii de un obiect și apăsarea tastei de interacțiune (ex: 'E').
   - Deschiderea ferestrei UI peste joc (jocul intră în pauză pe fundal).
4. **Faza 4: Inventarul și Meniul Principal**
   - Meniul de start (Play, Quit).
   - Sistemul de inventar (stocarea itemelor găsite și combinarea/folosirea lor).

---

## Împărțirea Sarcinilor (Lucru în Paralel)

Pentru a nu avea conflicte de cod pe GitHub (merge conflicts), tu și Gheorghe veți lucra pe sisteme complet separate, care apoi se vor uni.

### 💻 Sarcini pentru Bogdan (Engine, Hartă și Player)
Bogdan se va ocupa de lumea fizică a jocului și mișcare.
- [ ] **Setup-ul inițial:** Creezi `main.py`, setezi rezoluția ferestrei și Game Loop-ul de bază.
- [ ] **Design Harta (Tiled):** Creezi harta camerei în Tiled (o cameră simplă cu birou, ușă, dulap).
- [ ] **Integrarea Hărții (pytmx):** Scrii funcția care citește fișierul `.tmx` și desenează harta pe ecran în Pygame.
- [ ] **Mișcarea Jucătorului:** Creezi clasa `Player` (un dreptunghi/sprite care se mișcă la WASD).
- [ ] **Coliziuni:** Faci ca jucătorul să nu poată trece prin pereții și mobila din hartă.

### 🎨 Sarcini pentru Gheorghe (Interfață, Meniuri și Logică Inventar)
Gheorghe se va ocupa de ecranele care se suprapun peste joc și logica datelor. Poate testa codul lui într-un fișier separat (ex: `ui_test.py`) pe un ecran negru, până când îl integrați în jocul principal.
- [ ] **Meniul Principal:** Creează starea de `MainMenu` cu butoane de "Start Joc" și "Ieșire" (poate desena text simplu și niște butoane detectabile la click).
- [ ] **Logica Inventarului:** Creează o clasă `Inventory` care conține o listă de obiecte (ex: `['Cheie ruginita', 'Biletel']`). Nu are nevoie de joc pentru asta, e doar cod logic.
- [ ] **Overlay-ul de Interacțiune (Stil Minecraft):** Construiește o funcție care, când este apelată, desenează un panou gri semi-transparent în mijlocul ecranului.
- [ ] **Componentele UI din Overlay:** În panoul creat, adaugă logica pentru a afișa un titlu de obiect, o imagine mare în stânga și o descriere text în dreapta.

## Punctul de Întâlnire (Integrarea)
După ce terminați primele task-uri, veți lega codul astfel: 
Când *Tu* detectezi că Player-ul este lângă un dulap și apasă 'E', vei apela funcția creată de *Gheorghe* pentru a afișa Overlay-ul pe ecran.