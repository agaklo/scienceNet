# ScienceNet

Portal do wyszukiwania i przeglądania zdjęć z NASA Image and Video Library.

- **Backend:** FastAPI (Python) – katalog `backend/`
- **Frontend:** Next.js (React, SPA) – katalog `frontend/`
- **Dane:** najpierw własna baza danych, a gdy w niej nic nie ma – API NASA (`https://images-api.nasa.gov/search?q=...`)

## Dokumentacja
- [Specyfikacja i podział zadań](docs/01-specyfikacja.md)
- [Diagram przepływu danych (Draw.io)](docs/przeplyw-danych.drawio) – [podgląd PNG](docs/przeplyw-danych.png)
- [Zadania do importu w Asanie / Jirze (CSV)](docs/zadania-asana.csv)
- [Instrukcja: Google Docs, Asana, Draw.io, GitHub](docs/00-instrukcja-narzedzia.md)
- [Scenariusz demo](docs/02-scenariusz-demo.md)

## Uruchomienie

Potrzebne: Python 3.12+ i Node.js 20+ (bez bazy danych – SQLite tworzy się sam jako plik `backend/sciencenet.db`).

### Backend (FastAPI) – terminal 1
```powershell
cd backend
python -m venv .venv                      # tylko za pierwszym razem
.venv\Scripts\python -m pip install -r requirements.txt   # tylko za pierwszym razem
copy .env.example .env                    # tylko za pierwszym razem
.venv\Scripts\python -m uvicorn app.main:app --reload --port 8000
```
- http://localhost:8000/api/health – test działania
- http://localhost:8000/docs – dokumentacja API

Tłumaczenie opisów (Argos Translate) działa lokalnie. Przy pierwszym otwarciu zdjęcia z NASA backend jednorazowo pobiera model angielski → polski (potrzebny internet), potem działa bez sieci. Po aktualizacji projektu uruchom ponownie `pip install -r requirements.txt`.

### Frontend (Next.js) – terminal 2
```powershell
cd frontend
npm install                               # tylko za pierwszym razem
copy .env.example .env.local              # tylko za pierwszym razem
npm run dev
```
- http://localhost:3000 – aplikacja (wyszukiwarka, kolekcja, dodawanie i edycja zdjęć)

### Testy backendu
```powershell
cd backend
.venv\Scripts\python -m pytest
```
