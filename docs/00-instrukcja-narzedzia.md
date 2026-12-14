# Instrukcja krok po kroku – narzędzia (akapit 1)

## A. Google Docs – specyfikacja
1. Otwórz https://docs.google.com i zaloguj się kontem Google.
2. Kliknij **Pusty dokument** (duży „+”). Nazwij go: `ScienceNet – specyfikacja`.
3. Włącz Markdown: menu **Narzędzia → Ustawienia** → zaznacz **Włącz Markdown** → OK.
4. W VS Code otwórz `docs/01-specyfikacja.md`, zaznacz wszystko (Ctrl+A), skopiuj (Ctrl+C).
5. W Google Docs kliknij w dokument prawym przyciskiem → **Wklej z Markdown**
   (albo menu **Edytuj → Wklej z Markdown**). Nagłówki i tabele zamienią się na formatowanie.
6. Prawy górny róg **Udostępnij** → dodaj osoby, które mają widzieć dokument (np. prowadzącego).
7. Skopiuj link do dokumentu i wklej go w `README.md` w sekcji „Dokumentacja” (albo podeślij mi – wpiszę).

> Źródłem prawdy jest plik w repozytorium. Jeśli coś zmienisz w Google Docs, daj znać – przeniosę zmianę do pliku (lub odwrotnie).

## B. Asana – tablica zadań
1. Otwórz https://asana.com → **Get started** → zarejestruj się (darmowy plan „Personal” wystarczy). Można przez konto Google.
2. Po zalogowaniu: lewy górny róg **+ Utwórz** (**+ Create**) → **Projekt** (**Project**).
3. Wybierz **Importuj** (**Import**) → **CSV**.
4. Nazwa projektu: `ScienceNet`. Widok domyślny: **Tablica** (**Board**). Dalej.
5. Wybierz plik `docs/zadania-asana.csv` z katalogu projektu (`C:\Users\Aga\Projekty\FastApi_python_react_ai\scienceNet\docs\`).
6. Na ekranie mapowania kolumn sprawdź:
   - `Name` → **Task name**
   - `Section/Column` → **Section/Column**
   - `Description` → **Description**
   - `Tags` → **Tags**
   Kliknij **Import**.
7. Otrzymasz tablicę z kolumnami „Epik 0 … Epik 5” i 30 zadaniami.
   Jeśli wolisz kolumny statusów: dodaj sekcje **Do zrobienia / W trakcie / Do sprawdzenia / Zrobione**, a epiki zostaw jako tagi
   (lub zmień widok na **Lista**, gdzie epiki są sekcjami, a status zaznaczasz ptaszkiem).
8. Zadania 0.1–0.4 przeciągnij do **Zrobione** po wykonaniu kroków A, C, D.
9. **Udostępnij** (prawy górny róg) → zaproś osoby, które mają widzieć postęp.

### Jeśli jednak Jira (zamiast Asany)
1. https://www.atlassian.com/software/jira/free → zarejestruj się → utwórz projekt typu **Kanban** (szablon „Software”/„Scrum or Kanban”).
2. Ikona kółka zębatego / **Ustawienia systemu → Zewnętrzne systemy → Importuj z CSV** (może być pod „Import issues from CSV” w menu **…** projektu).
3. Wybierz ten sam plik CSV, zmapuj: `Name` → **Summary**, `Description` → **Description**, `Tags` → **Labels**, `Section/Column` → **Epic Name** lub **Labels**.

## C. Draw.io – diagram przepływu danych
1. Otwórz https://app.diagrams.net (to jest Draw.io w przeglądarce).
2. Przy wyborze miejsca zapisu wybierz **Google Drive** (zaloguj i zezwól) – diagram będzie obok specyfikacji.
3. Menu **Plik → Otwórz z → Urządzenie** (**File → Open from → Device**) i wskaż `docs/przeplyw-danych.drawio`.
4. Sprawdź diagram, ewentualnie popraw układ.
5. **Plik → Zapisz jako** → Google Drive (kopia online), oraz **Plik → Eksportuj jako → PNG** → zapisz w `docs/` jako `przeplyw-danych.png` (przyda się do Google Docs).
6. W Google Docs: **Wstaw → Obraz → Prześlij z komputera** → wybierz `przeplyw-danych.png` i wstaw pod rozdziałem „3.4 Logika wyszukiwania”.

## D. Git / GitHub
Repozytorium lokalne jest już podłączone do `https://github.com/agaklo/scienceNet.git` i ma pierwszy commit.
1. Sprawdź na https://github.com/agaklo/scienceNet, czy repozytorium istnieje (jeśli nie – **New repository**, nazwa `scienceNet`, **bez** README i .gitignore).
2. W VS Code otwórz terminal (**Terminal → New Terminal**) w katalogu `scienceNet` i wpisz:
   ```
   git push -u origin main
   ```
   Przy pierwszym pushu otworzy się okno logowania do GitHuba – zaloguj się.
3. Odśwież stronę repozytorium – powinny być widoczne `README.md`, `.gitignore` i katalog `docs/`.
