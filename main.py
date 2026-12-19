from fastapi import FastAPI

from app.database.init_db import initialize_database

from app.api import events, alerts, websocket, audit


app = FastAPI(
    title="IBVAP Real-Time Alert Generation & Event Logging",
    description="Module 8 of the Intelligent Border Video Analytics Platform",
    version="0.1.0"
)


app.include_router(events.router)
app.include_router(alerts.router)
app.include_router(websocket.router)
app.include_router(audit.router)


@app.on_event("startup")
def startup_event():
    """
    Initialize the database when the application starts.
    """

    initialize_database()


@app.get("/")
def root():
    return {
        "module": "Real-Time Alert Generation & Event Logging",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }