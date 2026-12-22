# Finance Tracker

Log income and expenses, then see each month at a glance. A Python REST API with a web dashboard on top.

[![Tests](https://github.com/EzekielB8/finance-tracker-api/actions/workflows/tests.yml/badge.svg)](https://github.com/EzekielB8/finance-tracker-api/actions/workflows/tests.yml)

**[Try an interactive preview](https://ezekielb8.github.io)** on my portfolio (open "Finance Tracker").

## What it does

- Add, view, edit and delete transactions through the API
- Summarize income, expenses and net for any month, or for a month in one specific year
- Explain what's wrong when input is invalid, with every problem listed at once
- Show it all in a dashboard with charts, search and filters

## Built with

Python, Flask, SQLAlchemy, SQLite and Chart.js. Tested with pytest, and the tests run on every push.

## Run it

You need Python 3.10 or newer.

```bash
git clone https://github.com/EzekielB8/finance-tracker-api
cd finance-tracker-api
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

Open <http://127.0.0.1:5000> for the dashboard. For auto-reload while developing, set `FLASK_DEBUG=1`.

## API

| Method | Endpoint | What it does |
|---|---|---|
| POST | `/transactions` | Add a transaction |
| GET | `/transactions` | List all transactions |
| GET | `/transactions/<id>` | Get one transaction |
| PUT | `/transactions/<id>` | Replace its amount, category and type |
| DELETE | `/transactions/<id>` | Delete it |
| GET | `/summary/<month>` | Totals for a month (1 to 12). Add `?year=2026` for one year; without it, every year is included |

```http
POST /transactions
Content-Type: application/json

{ "amount": 50.00, "category": "Food", "type": "expense" }
```

Invalid input returns a 400 with the reasons:

```json
{
  "error": "Validation failed",
  "details": ["Amount must be greater than 0"]
}
```

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

They cover valid and invalid input, edge cases, missing records and the monthly totals, using an in-memory database. `test.http` has the same kinds of requests for trying by hand in VS Code's REST Client.

## Known limits

- One user, no sign-in
- The dashboard's month filter combines all years
- Amounts are stored as floating-point numbers; a real money app should store cents as integers

## Author

Ezekiel Babara · [Portfolio](https://ezekielb8.github.io) · [LinkedIn](https://www.linkedin.com/in/ezekiel-babara-624560281/)
