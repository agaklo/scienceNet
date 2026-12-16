# ScienceNet – scenariusz demo

Czas: ok. 10 minut. Każdy krok: **co zrobić** → **co powiedzieć** → **które wymaganie pokazuje**.

## Przygotowanie (przed pokazem)

1. W `backend/.env` ustaw `STREAM_DELAY_MS=50` – zdjęcia będą wyraźnie pojawiać się po jednym.
2. Uruchom backend (terminal 1) i frontend (terminal 2) – instrukcja w `README.md`.
3. Ułóż okna: **przeglądarka** z http://localhost:3000 po lewej, **terminal backendu** po prawej (widać komunikaty „z bazy” / „pytam NASA”).
4. Wybierz frazy, których jeszcze nie szukano (podgląd w tabeli `search_queries` w `backend/sciencenet.db`), np. **Apollo 11** i **Hubble nebula**.
5. Przygotuj adres obrazka do dodania ręcznego, np.
   `https://upload.wikimedia.org/wikipedia/commons/c/c1/Saturn_-_April_25_2016_%2837612580000%29.png`
6. Otwórz przed pokazem jedno dowolne zdjęcie z NASA – backend pobierze model tłumaczący (jednorazowo) i go załaduje, więc na pokazie tłumaczenie pójdzie szybko.
7. W drugiej karcie otwórz:
   - Google Docs ze specyfikacją,
   - tablicę w Asanie,
   - diagram w Draw.io,
   - repozytorium na GitHubie.

Opcjonalnie – czysta baza: zatrzymaj backend (Ctrl+C), usuń plik `backend/sciencenet.db`, uruchom backend ponownie (utworzy pustą bazę). **Usuwa wszystkie zapisane zdjęcia.**

## Przebieg

### 1. Organizacja pracy (1 min)
- **Pokaż:** Google Docs → Asana (kolumna „Zrobione”) → diagram przepływu danych → GitHub (historia commitów).
- **Powiedz:** „Zadanie rozpisałam w specyfikacji i podzieliłam na 6 epików i 30 zadań w Asanie. Przepływ danych jest na diagramie w Draw.io. Kod jest w repozytorium na GitHubie.”
- **Wymaganie:** narzędzia, rozpisanie zadania, utrzymanie na git.

### 2. Pierwsze wyszukiwanie – API NASA (1,5 min)
- **Zrób:** w Wyszukiwarce wpisz `Apollo 11` → **Szukaj**.
- **Pokaż:**
  - kafelki pojawiają się jeden po drugim,
  - pomarańczowa plakietka **„z API NASA”**,
  - w terminalu: `brak w bazie – pytam API NASA` i `zapisano … z NASA`.
- **Powiedz:** „Tej frazy nie ma w bazie, więc backend pyta darmowe API NASA, zapisuje wyniki w bazie i od razu wysyła je strumieniem – po jednym zdjęciu.”
- **Wymaganie:** odpytanie API NASA, zapis do bazy, strumieniowe ładowanie.

### 3. Drugie wyszukiwanie – baza danych (1 min)
- **Zrób:** wpisz ` APOLLO 11 ` (wielkie litery, spacje) → **Szukaj**.
- **Pokaż:**
  - fioletowa plakietka **„z bazy danych”**,
  - w terminalu: `… z bazy danych w 0.01 s` – brak pytania do NASA.
- **Powiedz:** „Ta sama fraza – wielkość liter i spacje nie mają znaczenia. Teraz wyniki są z bazy, NASA nie jest odpytywana – to dużo szybsze.”
- **Wymaganie:** kolejne wyszukiwanie zaczyna się od bazy danych.

### 4. Lazy loading i SPA (1,5 min)
- **Zrób:** przewiń wyniki w dół.
- **Pokaż:** obrazki niżej na stronie ładują się dopiero przy przewijaniu (szary migający prostokąt → płynnie pojawiające się zdjęcie).
- **Zrób:** kliknij **Wstecz** w przeglądarce, potem **Dalej**.
- **Powiedz:** „Obrazki pobierają się dopiero, gdy zbliżają się do ekranu, każdy osobno i asynchronicznie. Cała aplikacja to SPA – przejścia bez przeładowania strony, a fraza jest w adresie, więc działa Wstecz i można wysłać link do wyników.”
- **Opcjonalnie:** F12 → zakładka **Network** → filtr **Img** – przy przewijaniu dochodzą kolejne obrazki.
- **Wymaganie:** lazy loading, SPA, ładowanie pojedyncze i asynchroniczne.

### 5. Read – szczegóły i kolekcja (1 min)
- **Zrób:** kliknij kafelek → kliknij zdjęcie (pełny ekran) → **Esc**.
- **Zrób:** zakładka **Kolekcja** → przewiń w dół.
- **Pokaż:** licznik „Wyświetlono 24 z …” rośnie przy przewijaniu.
- **Powiedz:** „Kolekcja to wszystkie zdjęcia z bazy. Kolejne strony doładowują się same przy przewijaniu. Podgląd pełnoekranowy i formularz to osobne fragmenty kodu – przeglądarka pobiera je dopiero, gdy są potrzebne.”
- **Wymaganie:** CRUD – Read, lazy loading kodu (`next/dynamic`), nieskończone przewijanie.

### 5a. Tłumaczenie modelem (1 min)
- **Zrób:** otwórz zdjęcie z NASA, którego jeszcze nie otwierano (np. z wyników „Hubble nebula”).
- **Pokaż:** napis „Tłumaczę tytuł i opis modelem…”, po chwili polski tytuł i opis; w terminalu backendu komunikat „Przetłumaczono zdjęcie … modelem Argos Translate (en→pl) w … s”.
- **Zrób:** kliknij **Oryginał (EN)**, potem **PL**.
- **Zrób:** wróć (← Wróć) i otwórz to samo zdjęcie jeszcze raz – tłumaczenie jest od razu, bo zapisało się w bazie.
- **Powiedz:** „Tłumaczy model Argos Translate, który działa lokalnie i za darmo. Tłumaczenie powstaje przy pierwszym otwarciu zdjęcia i zapisuje się w bazie. Po edycji tytułu lub opisu tłumaczenie robi się od nowa.”
- **Wymaganie:** tłumaczenie maszynowe (F7).

### 6. Create – dodanie zdjęcia (1 min)
- **Zrób:** **Dodaj zdjęcie** → tytuł `Saturn – zdjęcie z Wikipedii`, słowa kluczowe `saturn, pierścienie`, adres dużego zdjęcia z przygotowania → **Dodaj zdjęcie**.
- **Pokaż:** strona szczegółów z plakietką **„Moje”**; w Kolekcji filtr **Moje**.
- **Wymaganie:** CRUD – Create.

### 7. Update – edycja (45 s)
- **Zrób:** w szczegółach dodanego zdjęcia **Edytuj** → zmień tytuł → **Zapisz zmiany**.
- **Powiedz:** „Można edytować także zdjęcia z NASA – zmiany zostają przy kolejnych wyszukiwaniach, bo backend nie nadpisuje zdjęć, które już są w bazie.”
- **Wymaganie:** CRUD – Update.

### 8. Delete – usunięcie (45 s)
- **Zrób:** **Usuń** → potwierdź → Kolekcja.
- **Pokaż:** zdjęcia nie ma na liście.
- **Wymaganie:** CRUD – Delete.

### 9. Zaplecze techniczne (1 min, opcjonalnie)
- **Pokaż:** http://localhost:8000/docs – automatyczna dokumentacja API (wyszukiwanie, strumień, CRUD).
- **Pokaż:** w terminalu `cd backend` → `.venv\Scripts\python -m pytest` – testy automatyczne przechodzą.
- **Powiedz:** „Backend to FastAPI z bazą SQLite, frontend to Next.js. Testy działają bez internetu – API NASA jest w nich podmienione.”

## Możliwe pytania

| Pytanie | Odpowiedź |
|---------|-----------|
| Skąd wiadomo, że wyniki są z bazy? | Plakietka przy liczbie wyników, komunikat w terminalu backendu, pole `source` w odpowiedzi API, tabela `search_queries` w bazie. |
| Co, jeśli NASA nie działa? | Backend zwraca czytelny błąd (502), aplikacja się nie wywraca; frazy zapisane w bazie dalej działają. |
| Ile zdjęć pobieracie z NASA? | Pierwszą stronę wyników – do 100 zdjęć na frazę. |
| Dlaczego SQLite? | Darmowa, wbudowana w Pythona, bez instalacji i kont w chmurze; dzięki SQLAlchemy można ją wymienić, zmieniając jedną linię w `.env`. |
| Na czym polega strumieniowanie? | Backend wysyła odpowiedź linia po linii (format NDJSON – jedna linia = jedno zdjęcie), a frontend dorysowuje kafelek z każdą linią, nie czekając na całość. |
| Co się stanie po usunięciu wszystkich zdjęć frazy? | Następne wyszukiwanie tej frazy znów zapyta NASA. |
| Kto tłumaczy opisy? | Model tłumaczenia maszynowego Argos Translate (angielski → polski), uruchamiany na backendzie. Nie ma ręcznie wpisanych tłumaczeń. |
| Czemu nie tłumaczycie od razu przy wyszukiwaniu? | Jedna fraza to do 100 opisów – tłumaczenie wszystkich trwałoby długo. Tłumaczymy na żądanie i zapisujemy wynik w bazie. |

## Plan awaryjny
- **Brak internetu / NASA nie odpowiada:** pokaż wyszukiwanie frazy, która już jest w bazie (np. `saturn`) – działa bez NASA. Brak odpowiedzi NASA możesz pokazać jako zaletę: czytelny komunikat zamiast awarii.
- **Tłumaczenie pokazuje błąd „Tłumacz niedostępny”:** model nie został pobrany (brak internetu przy pierwszym użyciu). Strona dalej pokazuje oryginał – pomiń krok 5a.
- **Czerwony napis „Brak połączenia z backendem” w stopce:** backend nie działa – uruchom go ponownie w terminalu 1.
