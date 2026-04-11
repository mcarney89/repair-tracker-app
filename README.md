# Repair Request Web App

A minimal Flask app that lets users submit a repair request with:
- Name
- Company
- Tool Type
- Issue Description

On submit, it:
1. Saves the request to a local SQLite database (`repair_requests.db` by default)
2. Sends an email summary (or logs the summary to console if SMTP is not configured)

## Run locally

### 1) Create and activate a virtual environment
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2) Install dependencies
```bash
pip install -r requirements.txt
```

### 3) (Optional) Configure email settings
If these are not set, email content is printed in the terminal instead.

```bash
export SMTP_HOST="smtp.example.com"
export SMTP_PORT="587"
export SMTP_USER="your-user"
export SMTP_PASS="your-password"
export EMAIL_FROM="noreply@example.com"
export EMAIL_TO="repairs@example.com"
```

### 4) Run the app
```bash
python app.py
```

Then open: http://127.0.0.1:5000

## Notes
- Database path can be changed via `DB_PATH` environment variable.
- For production, set a secure `FLASK_SECRET_KEY`.
