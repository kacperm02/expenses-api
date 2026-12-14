# Expense Tracker

Prosta aplikacja do zarządzania wydatkami. Backend: FastAPI, SQLAlchemy i SQLite. Frontend: HTML, CSS i JavaScript.

## Funkcje

- Dodawanie, wyświetlanie, edycja i usuwanie wydatków.
- Filtrowanie po kategorii i sortowanie po kwocie.
- Statystyki: suma, liczba i średnia wydatków.
- Podsumowanie kwot według kategorii.
- Eksport danych do CSV.
- Dokumentacja API dostępna pod `/docs`.

## Uruchomienie na Windows

W terminalu PowerShell, w katalogu projektu:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Backend: http://127.0.0.1:8000  
Dokumentacja: http://127.0.0.1:8000/docs

W drugim terminalu:

```powershell
.\.venv\Scripts\python.exe -m http.server 5500 --directory frontend
```

Frontend: http://127.0.0.1:5500

## Baza danych

Migracja Alembic utworzy plik `expenses.db` i tabelę `expenses` po wykonaniu polecenia `alembic upgrade head`.

## Uwaga

To odtworzona wersja projektu na podstawie dotychczasowej pracy. Przed publikacją należy uruchomić testy, sprawdzić konfigurację środowiska produkcyjnego i dostosować `API_URL` w `frontend/script.js` do publicznego adresu backendu.
