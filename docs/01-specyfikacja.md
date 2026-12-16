# ScienceNet – specyfikacja i podział zadań

## 1. Cel projektu

Portal typu ScienceNet do wyszukiwania i przeglądania zdjęć naukowych z darmowego API NASA (NASA Image and Video Library). Wyniki są zapisywane we własnej bazie danych, a użytkownik może nimi zarządzać (pełny CRUD). Angielskie tytuły i opisy zdjęć są tłumaczone na polski przez model tłumaczenia maszynowego.

## 2. Wymagania

### 2.1 Funkcjonalne

| ID | Wymaganie |
|----|-----------|
| F1 | Wyszukiwanie zdjęć po frazie (np. „Supernova”). |
| F2 | Pierwsze wyszukiwanie danej frazy odpytuje API NASA: `https://images-api.nasa.gov/search?q=<fraza>&media_type=image`. |
| F3 | Wyniki z NASA są zapisywane w bazie danych. |
| F4 | Kolejne wyszukiwanie tej samej frazy zaczyna się od bazy danych; dopiero gdy w bazie nic nie ma – odpytujemy NASA. |
| F5 | Pełny CRUD na zdjęciach: dodawanie (Create), odczyt listy i szczegółów (Read), edycja (Update), usuwanie (Delete). |
| F6 | Zdjęcia ładują się strumieniowo, pojedynczo, asynchronicznie (każde pojawia się na ekranie, gdy tylko dotrze). |
| F7 | Tytuły i opisy zdjęć z NASA są tłumaczone na polski modelem tłumaczenia maszynowego (nie ręcznie); można przełączyć się na oryginał. |

### 2.2 Niefunkcjonalne

| ID | Wymaganie |
|----|-----------|
| N1 | Backend: Python + FastAPI. |
| N2 | Frontend: Next.js (React). |
| N3 | Aplikacja typu SPA – przejścia między widokami bez przeładowania strony. |
| N4 | Lazy loading – obrazy i cięższe komponenty ładowane dopiero, gdy są potrzebne. |
| N5 | Kod w VS Code, w katalogu `scienceNet`, wersjonowany w Git (GitHub). |
| N6 | Dokumentacja zadania w Google Docs, zadania w Asanie (lub Jirze), przepływ danych w Draw.io. |
| N7 | Tłumaczenie darmowe i lokalne – model działa na komputerze z backendem, bez płatnych usług w chmurze. |

## 3. Architektura

```
[Przeglądarka: Next.js SPA]
        │  HTTP (JSON / strumień NDJSON)
        ▼
[Backend: FastAPI] ──── SQLAlchemy ────► [Baza: SQLite – plik backend/sciencenet.db]
        │      └──────── wątek ──────────► [Model tłumaczący: Argos Translate en→pl]
        │  httpx (async)
        ▼
[NASA Image API: images-api.nasa.gov]
```

### 3.1 Struktura katalogów
```
scienceNet/
├── backend/          # FastAPI
│   ├── app/
│   │   ├── main.py       # start aplikacji, CORS, routery
│   │   ├── config.py     # ustawienia (.env)
│   │   ├── database.py   # połączenie z bazą
│   │   ├── models.py     # tabele (SQLAlchemy)
│   │   ├── schemas.py    # walidacja (Pydantic)
│   │   ├── nasa_client.py# klient API NASA
│   │   ├── translator.py # tłumaczenie maszynowe (Argos Translate)
│   │   ├── services/     # logika: "najpierw baza, potem NASA"
│   │   └── routers/      # endpointy: search, images (CRUD)
│   ├── tests/
│   └── requirements.txt
├── frontend/         # Next.js
└── docs/             # specyfikacja, diagramy, zadania
```

### 3.2 Baza danych
- **SQLite** – darmowa, wbudowana w Pythona, bez instalacji i bez kont w chmurze. Cała baza to jeden plik `backend/sciencenet.db`, tworzony automatycznie przy pierwszym uruchomieniu backendu.
- Plik bazy nie trafia do gita (`*.db` w `.gitignore`) – każdy, kto uruchomi projekt, dostaje własną, czystą bazę.
- Podgląd tabel w VS Code: darmowe rozszerzenie **SQLite Viewer** (kliknięcie w plik `.db` otwiera tabele).
- Dostęp przez SQLAlchemy – w razie potrzeby można później zmienić bazę, zmieniając tylko `DATABASE_URL` w `.env`.

### 3.3 Model danych

![Diagram przepływu danych](przeplyw-danych.png)

**images**

| Pole | Typ | Opis |
|------|-----|------|
| id | int, PK | identyfikator w naszej bazie |
| nasa_id | str, unikalny, nullable | id z NASA (puste dla zdjęć dodanych ręcznie) |
| title | str | tytuł |
| description | text | opis |
| date_created | datetime | data wykonania zdjęcia |
| center | str | centrum NASA (np. JPL) |
| keywords | JSON (lista) | słowa kluczowe |
| thumb_url | str | adres miniatury (`~thumb.jpg`) |
| image_url | str | adres większej wersji (`~medium.jpg`) |
| title_pl | str, nullable | tytuł przetłumaczony przez model (puste = jeszcze nieprzetłumaczony) |
| description_pl | text, nullable | opis przetłumaczony przez model |
| source | enum: `nasa` / `user` | skąd pochodzi rekord |
| created_at / updated_at | datetime | znaczniki czasu |

**search_queries** – zapamiętane frazy (cache)

| Pole | Typ | Opis |
|------|-----|------|
| id | int, PK | |
| query | str, unikalny | fraza znormalizowana (małe litery, bez spacji na końcach, pojedyncze spacje) |
| fetched_at | datetime | kiedy pobrano z NASA |

**search_query_images** – powiązanie fraza ↔ zdjęcia (wiele-do-wielu).

### 3.4 Logika wyszukiwania („najpierw baza”)
1. Użytkownik wpisuje frazę → frontend wywołuje `GET /api/search/stream?q=supernova`.
2. Backend normalizuje frazę i sprawdza w tabeli `search_queries`.
3. **Jest w bazie i ma zdjęcia** → zdjęcia czytane z bazy (NASA nie jest odpytywana).
4. **Nie ma w bazie (albo fraza nie ma już żadnych zdjęć)** → zapytanie do API NASA (async, `httpx`), zapis zdjęć i frazy do bazy.
   - pobieramy pierwszą stronę wyników NASA (do 100 zdjęć),
   - zdjęcie o tym samym `nasa_id` zapisujemy tylko raz, nawet jeśli pasuje do wielu fraz,
   - zdjęcie, które już jest w bazie, nie jest nadpisywane (zostają zmiany wprowadzone przez użytkownika),
   - gdy NASA nie odpowiada, backend zwraca błąd 502.
5. Backend wysyła wyniki strumieniowo – jedno zdjęcie = jedna linia JSON (NDJSON).
6. Frontend czyta strumień i dorysowuje kafelek z każdym kolejnym zdjęciem; sam obrazek ładuje się leniwie (dopiero gdy kafelek jest widoczny).

### 3.5 API (backend)

| Metoda | Ścieżka | Opis |
|--------|---------|------|
| GET | `/api/search?q=` | wyszukiwanie, cała odpowiedź naraz (JSON) – pole `source` mówi, czy wyniki są z bazy, czy z NASA |
| GET | `/api/search/stream?q=` | wyszukiwanie, odpowiedź strumieniowa NDJSON |
| GET | `/api/images?skip=&limit=&source=` | lista zdjęć od najnowszych (paginacja, opcjonalny filtr `nasa` / `user`) |
| GET | `/api/images/{id}` | szczegóły zdjęcia |
| POST | `/api/images` | dodanie zdjęcia |
| PUT | `/api/images/{id}` | edycja zdjęcia (wszystkie pola formularza) |
| DELETE | `/api/images/{id}` | usunięcie zdjęcia |
| POST | `/api/images/{id}/translate` | tłumaczenie tytułu i opisu modelem; wynik zapisany w bazie, kolejne wywołanie zwraca go od razu |
| GET | `/api/health` | test, czy backend działa |

Dokumentacja API generuje się automatycznie: `http://localhost:8000/docs`.

**Zasady CRUD**
- Ręcznie dodane zdjęcie dostaje `source = user` i nie ma `nasa_id`.
- Edytować i usuwać można każde zdjęcie – również pobrane z NASA. Poprawki zostają przy kolejnych wyszukiwaniach.
- Usunięte zdjęcie znika z wyników wszystkich fraz. Gdy fraza straci wszystkie zdjęcia, następne wyszukiwanie znów odpytuje NASA.
- Błędne dane (np. pusty tytuł, adres obrazka bez `http://` / `https://`) – kod 422; brak zdjęcia – kod 404.

**Format strumienia `/api/search/stream`** (NDJSON – każda linia to osobny JSON):

```
{"type": "meta", "query": "supernova", "source": "nasa", "count": 100}
{"type": "image", "image": {...}}      ← po jednej linii na każde zdjęcie
{"type": "end"}
```

Opcjonalne opóźnienie między zdjęciami ustawia się w `backend/.env`: `STREAM_DELAY_MS` (domyślnie 0).

### 3.6 Frontend (widoki SPA)

| Widok | Adres | Opis |
|-------|-------|------|
| Wyszukiwarka | `/?q=fraza` | pole wyszukiwania + siatka kafelków wypełniana strumieniowo; informacja, czy wyniki są z bazy, czy z NASA |
| Kolekcja | `/kolekcja` | wszystkie zdjęcia z bazy, „nieskończone przewijanie”, filtr: Wszystkie / Z NASA / Moje |
| Szczegóły zdjęcia | `/zdjecie/{id}` | duży podgląd (kliknięcie – pełny ekran), opis po polsku z przełącznikiem PL / Oryginał (EN), przyciski Edytuj / Usuń (z potwierdzeniem) |
| Dodawanie | `/dodaj` | formularz nowego zdjęcia |
| Edycja | `/zdjecie/{id}/edytuj` | ten sam formularz z wypełnionymi danymi |

**SPA** – przejścia między widokami przez `next/link` i `router.push` bez przeładowania strony; fraza wyszukiwania zapisywana w adresie (`?q=`) bez przeładowania, więc działa przycisk „Wstecz” i można wysłać link do wyników.

**Strumieniowanie** – frontend czyta odpowiedź `/api/search/stream` (`fetch` + `ReadableStream`) linia po linii i dorysowuje kafelek z każdym kolejnym zdjęciem. Nowe wyszukiwanie przerywa poprzedni strumień.

**Lazy loading**
- obrazki: `loading="lazy"` + `decoding="async"` – każdy pobierany osobno, dopiero gdy zbliża się do ekranu, i płynnie pojawia się po załadowaniu (zwykły `<img>`, bo adresy zdjęć dodanych przez użytkownika mogą prowadzić do dowolnych serwerów),
- kolekcja: `IntersectionObserver` doładowuje kolejne strony (po 24 zdjęcia) przed dojściem do końca listy,
- kod: `next/dynamic` – formularz i podgląd pełnoekranowy pobierane dopiero, gdy są potrzebne.

### 3.7 Tłumaczenie maszynowe
- **Model:** Argos Translate, pakiet angielski → polski. Darmowy, z otwartym kodem, działa lokalnie na komputerze z backendem – bez kont, kluczy i płatnych usług. Pakiet językowy pobiera się automatycznie przy pierwszym tłumaczeniu (jednorazowo, wymaga internetu), potem działa bez sieci.
- **Kiedy:** na żądanie – po otwarciu strony zdjęcia z NASA. Tłumaczenie wszystkich wyników od razu przy wyszukiwaniu trwałoby zbyt długo (do 100 opisów na frazę).
- **Zapis:** wynik trafia do pól `title_pl` i `description_pl`; przy kolejnym otwarciu jest od razu, bez ponownego uruchamiania modelu. Kafelki w wyszukiwarce i kolekcji pokazują polski tytuł, gdy tłumaczenie już istnieje.
- **Edycja:** zmiana tytułu lub opisu kasuje stare tłumaczenie; nowe powstaje przy następnym otwarciu zdjęcia.
- **Zdjęcia dodane ręcznie** (`source = user`) nie są tłumaczone – zakładamy, że są już po polsku.
- **Wydajność:** model działa na procesorze w osobnym wątku, więc w tym czasie serwer obsługuje inne zapytania. Gdy model jest niedostępny (np. brak internetu przy pierwszym pobraniu) – kod 503, a strona pokazuje oryginał z komunikatem.
- **Oznaczenie:** pod tytułem widać „Tłumaczenie maszynowe – Argos Translate (en→pl)”, a przełącznik PL / Oryginał (EN) pokazuje tekst źródłowy.
- **Wymienność:** model jest zamknięty w module `translator.py`; podmiana na inny (np. większy model lub usługę) nie wymaga zmian w reszcie kodu. W testach używany jest udawany tłumacz.
- **Istniejąca baza:** przy starcie backendu brakujące kolumny są dopisywane automatycznie – baza z wcześniej pobranymi zdjęciami działa bez kasowania.

## 4. Podział zadań (do Asany / Jiry)

Kolumny tablicy: **Do zrobienia → W trakcie → Do sprawdzenia → Zrobione**.

### Epik 0 – Organizacja
- 0.1 Specyfikacja w Google Docs
- 0.2 Tablica zadań w Asanie (import z CSV)
- 0.3 Diagram przepływu danych w Draw.io
- 0.4 Repozytorium Git + GitHub, README, .gitignore

### Epik 1 – Szkielet projektu
- 1.1 Backend: wirtualne środowisko Pythona, instalacja FastAPI, Uvicorn
- 1.2 Backend: struktura katalogów, `main.py`, endpoint `/api/health`, CORS
- 1.3 Backend: konfiguracja przez `.env`
- 1.4 Frontend: utworzenie projektu Next.js (TypeScript, App Router)
- 1.5 Frontend: połączenie z backendem (zmienna `NEXT_PUBLIC_API_URL`)

### Epik 2 – Baza danych i NASA
- 2.1 Połączenie z bazą (SQLAlchemy + SQLite)
- 2.2 Modele: `images`, `search_queries`, tabela powiązań
- 2.3 Klient API NASA (async `httpx`, timeout, obsługa błędów)
- 2.4 Mapowanie odpowiedzi NASA → model `Image`
- 2.5 Serwis wyszukiwania „najpierw baza, potem NASA”
- 2.6 Testy serwisu (z podmienionym API NASA)

### Epik 3 – CRUD
- 3.1 Schematy Pydantic (create / update / odpowiedź)
- 3.2 Endpointy CRUD `/api/images`
- 3.3 Testy endpointów CRUD
- 3.4 Frontend: lista i szczegóły zdjęcia
- 3.5 Frontend: formularz dodawania / edycji
- 3.6 Frontend: usuwanie z potwierdzeniem

### Epik 4 – Strumieniowanie, lazy loading, SPA
- 4.1 Backend: endpoint `/api/search/stream` (StreamingResponse, NDJSON)
- 4.2 Frontend: odczyt strumienia (`fetch` + `ReadableStream`) i dorysowywanie kafelków pojedynczo
- 4.3 Frontend: lazy loading obrazków
- 4.4 Frontend: nieskończone przewijanie kolekcji (IntersectionObserver)
- 4.5 Frontend: `next/dynamic` dla cięższych komponentów
- 4.6 SPA: nawigacja `next/link`, brak przeładowań, stany ładowania i błędów

### Epik 5 – Domknięcie
- 5.1 README: jak uruchomić projekt
- 5.2 Przegląd kodu i poprawki
- 5.3 Prezentacja / demo

### Epik 6 – Tłumaczenie
- 6.1 Backend: moduł tłumacza (Argos Translate en→pl, pobieranie modelu przy pierwszym użyciu)
- 6.2 Backend: pola `title_pl` / `description_pl` i dopisywanie brakujących kolumn w istniejącej bazie
- 6.3 Backend: endpoint `POST /api/images/{id}/translate`, kasowanie tłumaczenia po edycji tekstu
- 6.4 Testy tłumaczenia (z podmienionym modelem)
- 6.5 Frontend: tłumaczenie na stronie zdjęcia, przełącznik PL / Oryginał (EN), polskie tytuły na kafelkach

## 5. Kolejność realizacji
1. Organizacja.
2. Najpierw szkielet backendu i frontendu (Epik 1), bo bez niego nie ma gdzie podpiąć API NASA.
3. Baza i NASA (Epik 2).
4. CRUD, strumieniowanie, lazy loading, SPA (Epiki 3 i 4).
5. Domknięcie (Epik 5).
6. Tłumaczenie (Epik 6).
