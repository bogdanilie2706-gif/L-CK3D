# Escape Room 2D 🧩

Acesta este proiectul nostru de joc 2D puzzle/escape room, realizat în Python folosind Pygame-CE și Tiled.

## 🛠️ Configurarea Proiectului (Pentru prima rulare)

Dacă abia ai clonat proiectul (`git clone`), urmează acești pași pentru a-l rula:

### 1. Crearea mediului virtual (venv)
Mediul virtual (venv) este un folder local în care instalăm pachetele Python, astfel încât să nu ne încurcăm cu alte proiecte.
* Deschide terminalul în folderul proiectului.
* Rulează comanda:
  ```bash
  python -m venv venv
  ```
  *(Dacă folosești Mac/Linux, comanda este `python3 -m venv venv`)*

### 2. Activarea mediului virtual
Acest pas trebuie făcut **de fiecare dată** când deschizi un terminal nou pentru a lucra.
* **Pe Windows (Command Prompt sau VS Code):**
  ```bash
  venv\Scripts\activate
  ```
* **Pe Mac / Linux / Windows WSL:**
  ```bash
  source venv/bin/activate
  ```
*(Vei ști că a funcționat dacă la începutul liniei din terminal scrie `(venv)` cu verde).*

### 3. Instalarea dependențelor
Cu mediul virtual activat, instalează bibliotecile necesare din `requirements.txt`:
```bash
pip install -r requirements.txt
```

---

## 🚀 Ghid Git (Cum lucrăm împreună)

Pentru ca tu și colegul tău să nu vă stricați codul reciproc, urmați acest ciclu de lucru:

### 1. Înainte să te apuci de lucru (Sincronizare)
Ia întotdeauna ultima variantă a codului:
```bash
git checkout main
git pull
```

### 2. Începerea unei funcționalități noi (Branch)
Nu scrie cod direct pe `main`. Creează o ramură nouă a ta:
```bash
git checkout -b <numele-tau>-<sarcina>
# Exemplu: git checkout -b gheorghe-inventar sau git checkout -b harta-noua
```

### 3. Salvarea progresului
Ai scris cod și funcționează. Salvează-l:
```bash
git add .
git commit -m "Descriere scurta si clara a ceea ce ai facut"
```

### 4. Trimiterea pe GitHub
Trimite ramura ta pe GitHub:
```bash
git push -u origin <numele-ramurii>
```

### 5. Unirea (Pull Request)
* Intră pe site-ul GitHub.
* Va apărea un buton galben/verde cu **"Compare & pull request"**.
* Apasă-l și lasă celălalt membru al echipei să accepte modificarea ta (merge) către `main`.