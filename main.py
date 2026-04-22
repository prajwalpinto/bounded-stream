from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import sqlite3
from datetime import date, datetime, timedelta

DB_PATH = "data/app.db"

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# ---------- DB ----------
def get_db():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    db = get_db()
    db.executescript("""
    CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        start_time TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        due_date DATE NOT NULL,
        amount REAL,
        recurring BOOLEAN DEFAULT 0,
        interval_days INTEGER
    );
    """)
    db.commit()

# ---------- SCHEDULER ----------
scheduler = BackgroundScheduler()

def payment_reminders():
    db = get_db()
    today = date.today().isoformat()

    payments = db.execute(
        "SELECT id, name, recurring, interval_days FROM payments WHERE due_date=?",
        (today,)
    ).fetchall()

    for p in payments:
        print(f"Reminder: {p[1]} is due today")

        if p[2]:  # recurring
            next_date = (date.today() + timedelta(days=p[3])).isoformat()
            db.execute(
                "UPDATE payments SET due_date=? WHERE id=?",
                (next_date, p[0])
            )

    db.commit()

@app.on_event("startup")
def startup():
    init_db()
    scheduler.add_job(payment_reminders, CronTrigger(hour=9))
    scheduler.start()

# ---------- ROUTES ----------
@app.get("/", response_class=HTMLResponse)
def daily_view(request: Request, day: str | None = None):
    db = get_db()
    selected_day = date.fromisoformat(day) if day else date.today()

    events = db.execute(
        "SELECT * FROM events WHERE date(start_time)=? ORDER BY start_time",
        (selected_day.isoformat(),)
    ).fetchall()

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "events": events,
            "day": selected_day.isoformat(),
            "today": date.today().isoformat(),
            "tomorrow": (selected_day + timedelta(days=1)).isoformat(),
        },
    )

# ---------- EVENTS ----------
@app.post("/events")
def create_event(
    title: str = Form(...),
    start_time: str = Form(...),
    day: str = Form(...)
):
    db = get_db()
    db.execute(
        "INSERT INTO events (title, start_time) VALUES (?, ?)",
        (title, start_time)
    )
    db.commit()
    return RedirectResponse(f"/?day={day}", 303)

@app.post("/events/{event_id}/edit")
def edit_event(
    event_id: int,
    title: str = Form(...),
    start_time: str = Form(...),
    day: str = Form(...)
):
    db = get_db()
    db.execute(
        "UPDATE events SET title=?, start_time=? WHERE id=?",
        (title, start_time, event_id)
    )
    db.commit()
    return RedirectResponse(f"/?day={day}", 303)

@app.post("/events/{event_id}/delete")
def delete_event(event_id: int, day: str = Form(...)):
    db = get_db()
    db.execute("DELETE FROM events WHERE id=?", (event_id,))
    db.commit()
    return RedirectResponse(f"/?day={day}", 303)

# ---------- PAYMENTS ----------
@app.post("/payments")
def add_payment(
    name: str = Form(...),
    due_date: str = Form(...),
    amount: float = Form(...),
    recurring: bool = Form(False),
    interval_days: int = Form(0)
):
    db = get_db()
    db.execute("""
        INSERT INTO payments (name, due_date, amount, recurring, interval_days)
        VALUES (?, ?, ?, ?, ?)
    """, (name, due_date, amount, recurring, interval_days))
    db.commit()
    return RedirectResponse("/", 303)
``