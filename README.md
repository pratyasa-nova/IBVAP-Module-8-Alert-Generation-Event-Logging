IBVAP — Real-Time Alert Generation & Event Logging
Module 8 of the Intelligent Border Video Analytics Platform

This module is responsible for receiving events from upstream IBVAP modules, generating and managing alerts, broadcasting alerts in real time, handling operator actions, sending notifications for serious incidents, and maintaining a complete audit trail.

Features
M1 — Event Processing & Logging

Receives normalized events from upstream modules and stores every incoming event in the database.

M2 — Alert Generation & Deduplication

Creates alerts from incoming events and prevents duplicate alerts from being created for the same source event.

M3 — Live Dashboard Feed

Broadcasts newly created alerts to connected dashboard clients in real time using WebSocket.

M4 — Acknowledgment & Disposition

Allows operators to perform the following actions on alerts:
Acknowledge
Confirm
Dismiss

Every operator action is recorded for auditing.

M5 — External Notifications

Processes notifications for serious alerts such as:

High severity
Critical severity

The current implementation uses a notification service that can later be connected to an external C2 system, webhook, SMS service, or other notification platform.

M6 — Audit Logging

Provides access to the complete history of:

Incoming events
Generated alerts
Operator actions

Architecture

Upstream Modules
       │
       ▼
 POST /events/
       │
       ▼
Incoming Event Validation
       │
       ▼
 Event Logging
       │
       ▼
 Alert Generation
       │
       ▼
 Deduplication
       │
       ├───────────────┐
       ▼               ▼
 Alert Database   Notification Service
       │
       ▼
 WebSocket Broadcast
       │
       ▼
 Live Dashboard
       │
       ▼
 Operator Actions
       │
       ▼
 Operator Action Logs
       │
       ▼
 Audit APIs

 Project Structure

 real-time-alert-generation-event-logging/
│
├── app/
│   │
│   ├── api/
│   │   ├── alerts.py
│   │   ├── audit.py
│   │   ├── events.py
│   │   └── websocket.py
│   │
│   ├── database/
│   │   ├── database.py
│   │   ├── init_db.py
│   │   └── tables.py
│   │
│   ├── models/
│   │   ├── alert.py
│   │   └── events.py
│   │
│   ├── services/
│   │   ├── alert_service.py
│   │   ├── event_service.py
│   │   └── notification_service.py
│   │
│   └── main.py
│
├── data/
├── reference/
├── tests/
│
├── ARCHITECTURE.md
├── CONTRACTS.md
├── DESIGN.md
├── PHASES.md
├── PRD.md
├── README.md
├── requirements.txt
├── RULES.md
└── WORKFLOW.md

Installation

Create and activate a virtual environment:

python -m venv .venv
Windows PowerShell
.venv\Scripts\Activate.ps1

Install the required dependencies:

pip install -r requirements.txt

Running the Module

Start the FastAPI server:

uvicorn app.main:app --reload

The server will run at:

http://127.0.0.1:8000

Swagger API documentation:

http://127.0.0.1:8000/docs

Main API Endpoints
Event Processing
POST /events/

Receives an incoming event, logs it, creates an alert, processes notifications, and broadcasts the alert to connected dashboard clients.

Alert Management
GET /alerts/

Returns all alerts.

Optional filtering is available for:

Severity
Disposition
GET /alerts/{alert_id}

Returns information about a specific alert.

Operator Actions
POST /alerts/{alert_id}/action

Allows an operator to:

acknowledge
confirm
dismiss

Example action body:

{
  "action": "acknowledge",
  "actor": "operator-001",
  "details": "Alert reviewed and acknowledged."
}

Operator Action History
GET /alerts/{alert_id}/actions

Returns the complete action history for a specific alert.

Audit APIs
Event Audit Log
GET /audit/events

Returns all incoming events stored by Module 8.

Alert Audit Log

GET /audit/alerts

Returns all generated alerts.

Operator Action Audit Log
GET /audit/operator-actions

Returns all recorded operator actions.

WebSocket

The WebSocket endpoint for receiving live alerts is:

ws://127.0.0.1:8000/ws/alerts

When a new alert is generated, it is broadcast to all connected dashboard clients.

Database

The module currently uses SQLite for development.

The database is automatically initialized when the application starts.

The main database tables are:

event_logs
alerts
operator_action_logs

Integration with the Main IBVAP Project

Module 8 is designed to receive normalized events from other IBVAP modules according to the shared CONTRACTS.md.

Upstream modules can send events to:

POST /events/

Module 8 processes the event and provides:

Event logging
Alert generation
Deduplication
Real-time dashboard updates
Notification handling
Operator actions
Complete audit history

The dashboard can consume alerts through the REST APIs or the WebSocket endpoint.

Current Development Status
Completed
 Event processing and logging
 Alert generation
 Basic duplicate prevention
 Alert storage
 Real-time WebSocket broadcasting
 Severity-based notification handling
 Operator acknowledgment
 Alert confirmation
 Alert dismissal
 Operator action audit logging
 Event audit API
 Alert audit API
 Operator action audit API
Module Ownership

Module 8 — Real-Time Alert Generation & Event Logging

Part of the Intelligent Border Video Analytics Platform (IBVAP).