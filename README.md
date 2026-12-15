# Student Attendance API

A small FastAPI + MySQL project to add students, mark attendance and see student-wise attendance.

## Run on your machine (no MySQL needed, uses a small SQLite file)

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    uvicorn app.main:app --reload

Open /docs to try every endpoint in the browser.

## Run with Docker (API + MySQL)

    docker compose up -d --build
    docker compose ps

## Test

    pytest

## Endpoints

| Method | Endpoint | What it does |
|--------|----------|--------------|
| POST | /api/v1/students | Add a student |
| GET | /api/v1/students | List all students |
| GET | /api/v1/students/{id} | Get one student |
| DELETE | /api/v1/students/{id} | Delete a student and their attendance |
| POST | /api/v1/attendance | Mark present or absent (same day again = change it) |
| GET | /api/v1/attendance?day=2026-12-15 | Everyone marked on one day (default today) |
| GET | /api/v1/students/{id}/attendance | One student's attendance by date |
| GET | /api/v1/students/{id}/summary | Present, absent and percentage |
| GET | /health | Is the app running |

## Branches

| Branch | Purpose |
|--------|---------|
| main | Base of the project |
| dev | Developers join and check features |
| sandbox | Testing before going live |
| prod | Final live version |

Work is done in feature/<name> branches and merged through pull requests.
Tested on Ubuntu Linux.
