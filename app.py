import os
import sqlite3
import smtplib
from datetime import datetime
from email.message import EmailMessage
from flask import Flask, render_template, request, redirect, url_for, flash

DB_PATH = os.environ.get("DB_PATH", "repair_requests.db")
SMTP_HOST = os.environ.get("SMTP_HOST")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
SMTP_USER = os.environ.get("SMTP_USER")
SMTP_PASS = os.environ.get("SMTP_PASS")
EMAIL_FROM = os.environ.get("EMAIL_FROM", "noreply@example.com")
EMAIL_TO = os.environ.get("EMAIL_TO", "ops@example.com")

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret")


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS repair_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            company TEXT NOT NULL,
            tool_type TEXT NOT NULL,
            issue_description TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def send_email_summary(record):
    subject = f"New Repair Request: {record['tool_type']}"
    body = (
        "A new repair request was submitted.\n\n"
        f"Name: {record['name']}\n"
        f"Company: {record['company']}\n"
        f"Tool Type: {record['tool_type']}\n"
        f"Issue Description: {record['issue_description']}\n"
        f"Submitted At (UTC): {record['created_at']}\n"
    )

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = EMAIL_FROM
    msg["To"] = EMAIL_TO
    msg.set_content(body)

    if not SMTP_HOST:
        print("SMTP_HOST not configured. Email not sent; summary below:")
        print(body)
        return

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as smtp:
        smtp.starttls()
        if SMTP_USER and SMTP_PASS:
            smtp.login(SMTP_USER, SMTP_PASS)
        smtp.send_message(msg)


@app.route("/", methods=["GET", "POST"])
def submit_request():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        company = request.form.get("company", "").strip()
        tool_type = request.form.get("tool_type", "").strip()
        issue_description = request.form.get("issue_description", "").strip()

        if not all([name, company, tool_type, issue_description]):
            flash("All fields are required.", "error")
            return render_template("index.html")

        created_at = datetime.utcnow().isoformat(timespec="seconds")

        conn = get_db_connection()
        conn.execute(
            """
            INSERT INTO repair_requests (name, company, tool_type, issue_description, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (name, company, tool_type, issue_description, created_at),
        )
        conn.commit()
        conn.close()

        record = {
            "name": name,
            "company": company,
            "tool_type": tool_type,
            "issue_description": issue_description,
            "created_at": created_at,
        }
        send_email_summary(record)

        flash("Repair request submitted.", "success")
        return redirect(url_for("submit_request"))

    return render_template("index.html")


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
