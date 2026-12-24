# L?CK3D

Un escape room 2D vazut de sus, facut in Python cu Pygame-CE si Tiled.

E noaptea de Ajun. In cabana de la Polul Nord, Mos Craciun a fost gasit fara suflare, iar curentul e taiat. Tu esti detectivul: cauti indicii, rezolvi puzzle-uri, deschizi camerele ascunse si afli cine e vinovatul.

![Inceputul jocului, pe intuneric](docs/intuneric.png)

| Cabana cu lumina aprinsa | Atelierul, la panoul cu reni | Panoul deschis |
|---|---|---|
| ![Cabana](docs/cabana.png) | ![Atelierul](docs/atelier.png) | ![Panoul renilor](docs/reni.png) |

## Cum pornesti jocul

Ai nevoie de Python 3 (l-am rulat cu 3.12 si 3.14) si de Git.

```bash
git clone https://github.com/bogdanilie2706-gif/L-CK3D.git
cd L-CK3D
```

### Windows

```powershell
python -m venv venv
venv\Scripts\python -m pip install -r requirements.txt
venv\Scripts\python src\main.py
```

### Linux, Mac sau WSL

```bash
make setup
make run
```

In WSL sunetul poate sa paraie sau sa intarzie. Daca esti pe Windows, porneste jocul direct din Windows.

## Controale

| Tasta | Ce face |
|---|---|
| **W A S D** | mers |
| **Shift stanga** | sprint |
| **E** | interactioneaza cu obiectul din fata, trece la pagina urmatoare din dialog |
| **1-8** sau rotita | alege un obiect din inventar |
| **I** sau click dreapta pe slot | inspecteaza obiectul ales |
| **J** | notitele detectivului |
| **Ctrl + rotita**, **+** / **-** | zoom |
| **P** | ecran complet |
| **ESC** | pauza, inchide fereastra deschisa |
| **M** | meniul principal, din pauza |
| **F3** | arata coliziunile si zonele de interactiune |

<details>
<summary><b>Rezolvarea completa (spoiler)</b></summary>

1. Deschizi cutia electrica de langa usa cu cifrul **1224** si se aprinde lumina.
2. Iei switcher-ul radio de la Mos, apoi calendarul si poza de pe birou.
3. Te uiti la cadoul desfacut de langa brad, apoi la semineu. Acolo gasesti initialele a trei autori.
4. La dulapul cu carti din stanga tragi „Un cantec de Craciun”, „Spargatorul de nuci” si „Mica vanzatoare de chibrituri”. Se deschide atelierul.
5. La radio, pe 101.2, canta colindul cu ordinea renilor. O pui la panoul din atelier: Dasher, Dancer, Prancer, Vixen, Comet, Cupid, Donder, Blitzen. Se deschide camera cu seifuri.
6. Citesti biletul din camera cu seifuri si inspectezi calendarul din inventar cu **I**. Dancer face schimb cu ultimul.
7. Pui ordinea noua la panou: Dasher, Blitzen, Prancer, Vixen, Comet, Cupid, Donder, Dancer. Se deschid seifurile.
8. Iei cele doua liste si iesi pe usa cabanei.

</details>

## Structura proiectului

```
src/
  main.py       bucla jocului si modurile (meniu, joc, pauza, final)
  settings.py   setari generale: fereastra, viteza, zoom, cai
  world/        harta, playerul, camera, obiectele, intunericul
  logic/        starea jocului, inventarul, interactiunile, notitele
  ui/           meniul, hotbar-ul, dialogurile, ferestrele de puzzle, radioul
data/           textele, itemele si configurarea puzzle-urilor (JSON)
assets/         harta, sprite-urile, imaginile si colindele
```

## Reguli pentru harta

Harta e `assets/maps/cabana.tmx` si se editeaza in Tiled. Tile-urile au 32 × 32 px. Fisierele `cabana.tmx`, `cabana.tsx` si `cabana.png` stau in acelasi folder.

Numele layerelor se scriu exact asa:

| Layer | Ce contine |
|---|---|
| `Podea`, `Pereti`, `Decor`, `Urme` | tot ce e mereu sub player |
| `Obiecte` | mobila prin spatele careia poate trece playerul |
| `Raft1`, `Raft2`... | tot ca `Obiecte`, pentru lucruri care se suprapun |
| `Stare_...` | ce apare sau dispare in timpul jocului, dupa `vizibil_daca` de pe layer |
| `Deasupra` | tot ce e mereu peste player |
| `Acoperis...` | ce se vede peste camerele ascunse pana se deschid |
| `Coliziuni` | dreptunghiurile prin care nu se trece |
| `Interactiuni` | obiectele pe care apesi E |
| `Spawn` | punctul `spawn_start`, de unde porneste playerul |
| `Ascunse` | camerele ascunse, cu `ascuns_daca` |

Un obiect din `Interactiuni` are un nume si proprietatile lui, toate de tip string:

| Proprietate | Ce face |
|---|---|
| `tip` | obligatorie: `inspect`, `pickup`, `door` sau `puzzle` |
| `text` | ce apare cand apesi E |
| `item` | la `pickup`, id-ul din `data/items.json` |
| `necesita` | conditia ca sa mearga |
| `text_blocat` | ce apare daca nu e indeplinita conditia |
| `seteaza_flag` | flagul pornit dupa interactiune |
| `vizibil_daca` | obiectul exista doar cat e adevarata conditia |

Conditiile arata asa: `flag:lumina_aprinsa`, `!flag:lumina_aprinsa` sau `item:switcher_radio`. Mai multe conditii se despart prin virgula si trebuie sa fie toate adevarate.

Greselile din harta apar in consola cu `[level]` in fata, iar cu **F3** vezi in joc coliziunile si interactiunile.

## Cum lucram

1. Pornim de la `main` la zi: `git checkout main`, apoi `git pull`.
2. Facem un branch nou pentru fiecare lucru: `git checkout -b nume-sarcina`.
3. Dupa commit, trimitem branch-ul: `git push -u origin nume-sarcina`.
4. Deschidem un pull request, iar celalalt il verifica inainte de merge in `main`.

## Echipa

* **Bogdan**: harta si tileset-ul, playerul si camera, coliziunile, obiectele din camera si camerele ascunse
* **Gheorghe**: starea jocului si inventarul, meniul si interfata, dialogurile, puzzle-urile si radioul
