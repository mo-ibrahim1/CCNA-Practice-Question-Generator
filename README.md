# CCNA Practice Question Generator (Web App) v5

Local web app that generates original, exam-style CCNA (200-301) practice questions and exports them as JSON.

## Run

### Option A (Recommended): Python (no dependencies)

- Start the server:
  - `python server.py`
- Open:
  - `http://localhost:3000`

### Option B: Node.js (Express)

- Install dependencies:
  - `npm install`
- Start:
  - `npm start`
- Open:
  - `http://localhost:3000`

## UI Features

- Study mode: preview questions, toggle answers, download/print filtered JSON (optional include answers).
- Search & filter: filter generated results by domain/difficulty + free-text search.
- Exam mode: start/resume from filtered results, timer, submit for score, review incorrect/unanswered/flagged, per-question flag + notes, export exam questions, export results, print/PDF.
- Language toggle: English/Arabic UI (questions remain English).

## API

- `POST /api/questions`
  - Body (JSON): `{ "count": 50, "seed": "optional", "startId": 1 }` (count supports `1` to `2000`)
  - Optional filters:
    - `domains`: array of CCNA domains
    - `difficulties`: `["easy","medium","hard"]` subset
    - `order`: `"sorted"` or `"random"`
  - Returns: array of question objects with `id`, `question`, `options`, `correct_answer`, `category`, `difficulty`
