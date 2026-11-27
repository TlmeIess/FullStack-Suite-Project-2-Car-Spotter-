# Car Spotter Log

A small full-stack app for recording individual car sightings. Each sighting stores its make, model, year, color, location, date spotted, and optional notes.

## Stack and structure

- `backend/`: FastAPI API, SQLAlchemy model, and SQLite database.
- `frontend/`: Flask/Jinja pages that communicate with the API over HTTP.
- `tests/`: API tests using an isolated SQLite database.

The API supports `POST` and `GET /sightings`, plus `GET`, `PUT`, and `DELETE /sightings/{sighting_id}`.

## Setup

Use Python 3.10 or newer. From the project root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

## Run

Start the API in one terminal:

```powershell
py -m uvicorn backend.main:app --reload
```

Start the frontend in another terminal:

```powershell
py -m flask --app frontend.app run --debug
```

Open `http://127.0.0.1:5000`. API documentation is available at `http://127.0.0.1:8000/docs`. Configure `API_BASE_URL` if the frontend needs to use a different backend address.

## Tests

Run the API tests from the project root:

```powershell
py -m pytest
```
