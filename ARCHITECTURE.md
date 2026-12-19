# IBVAP — Intelligent Border Video Analytics Platform
## System Architecture & Module Index

> This document is the system-level index. Detailed, buildable specs for each of the
> 8 project modules live in their own self-contained folders under `modules/` — each
> with its own `ARCHITECTURE.md`, `PHASES.md`, `RULES.md`, `PRD.md`, and `DESIGN.md`.
> This file shows how the modules fit together, what infrastructure is shared between
> them, and who owns what.

---

## 1. Design Principles

1. **Software-defined, hardware-agnostic.** No dependency on proprietary smart-camera
   firmware. Anything that speaks RTSP/ONVIF works.
2. **Model-swappable, not model-locked.** Every AI component sits behind a stable
   internal interface so a newer model can replace it without touching the rest of the
   system.
3. **Edge-first, cloud-optional.** Detection, tracking, and fence-crossing logic must
   work fully offline at the edge; central servers aggregate, correlate, and archive
   when connectivity exists.
4. **Human-in-the-loop by design.** The platform raises alerts and evidence; it never
   takes an autonomous action.
5. **Config over code.** Geofences, alert rules, and thresholds live in the database and
   are edited by authorized operators — never hardcoded.
6. **Auditability.** Every detection, match, and alert is logged with model version,
   confidence score, and operator action.
7. **Module ownership.** Each of the 8 capability modules below is independently
   buildable, testable, and owned — coordination happens through shared event/data
   contracts, not shared code.

---

## 2. High-Level System Diagram

```
 ┌─────────────────────────────────────────────────────────────────────┐
 │                        EXISTING CCTV / IP CAMERAS                     │
 └───────────────────────────────┬───────────────────────────────────────┘
                                  │ RTSP
                    ┌─────────────▼─────────────┐
                    │   EDGE INGESTION (shared)   │
                    └─────────────┬─────────────┘
        ┌─────────────────────────┼─────────────────────────┐
        ▼                         ▼                          ▼
┌───────────────┐      ┌───────────────────┐        ┌───────────────────┐
│ [Module 1]     │      │ [Module 2]         │        │ [Module 7]         │
│ Human Detection│      │ Vehicle Detection  │        │ Night-Time         │
│ & Tracking     │      │ & Classification   │        │ Movement Detection │
└───────┬────────┘      └─────────┬──────────┘        └─────────┬──────────┘
        │                         │                              │
        ▼                         ▼                              │
┌───────────────┐      ┌───────────────────┐                    │
│ [Module 3]     │      │ [Module 4]         │                    │
│ Face Detection │      │ ANPR               │                    │
└───────┬────────┘      └─────────┬──────────┘                    │
        │                         │                                │
        └────────────┬────────────┴────────────────┬───────────────┘
                      ▼                              ▼
            ┌───────────────────┐         ┌───────────────────────┐
            │ [Module 5]         │         │ [Module 6]              │
            │ Virtual Fence      │◄───────►│ Suspicious Activity     │
            │ Intrusion Detection│         │ Detection               │
            └─────────┬──────────┘         └────────────┬────────────┘
                      └─────────────────┬────────────────┘
                                         ▼
                             ┌─────────────────────────┐
                             │ [Module 8]                │
                             │ Real-Time Alert Generation │
                             │ & Event Logging            │
                             └─────────────┬─────────────┘
                                           ▼
                             ┌─────────────────────────┐
                             │   COMMAND DASHBOARD        │
                             └─────────────────────────┘
```

---

## 3. Shared Platform Services (not owned by a single module)

These underpin every module above but aren't one of the 8 capability points — they need
an explicit owner too (team lead, or rotated), even though they don't map to a single
teammate's module.

| Service | Tech | Notes |
|---|---|---|
| Stream decode/mux | GStreamer, NVIDIA DeepStream SDK | Feeds every detection module |
| Event/alert bus | Kafka (or Redis Streams) | Every module publishes/consumes here |
| Backend API core | FastAPI, auth/RBAC framework | Each module's API lives in its own sub-app under this core |
| Relational + spatial DB | PostgreSQL + PostGIS | Geofences, enrollment, parameter config |
| Time-series DB | TimescaleDB | Event/alert history |
| Object storage | MinIO / S3-compatible | Snapshots, clips |
| Cache/pub-sub | Redis | Config hot-reload |
| Dashboard shell | React + Next.js, Tailwind, shadcn/ui | Each module owns specific UI within it — see each module's `DESIGN.md` |
| Containerization/orchestration | Docker, Kubernetes (K3s at edge) | — |
| Model lifecycle | MLflow / lightweight registry | — |
| Monitoring | Prometheus + Grafana | — |
| Security baseline | mTLS, RBAC, audit log, air-gapped deploy option | — |

---

## 4. Module Index

| # | Module | Scope (one line) | Primary phase | Folder | Owner | Status |
|---|---|---|---|---|---|---|
| 1 | Human Detection & Tracking | Detect + track humans, publish track events | Phase 3 | `modules/human-detection-tracking/` | _TBD_ | Not Started |
| 2 | Vehicle Detection & Classification | Detect + classify vehicles | Phase 3 | `modules/vehicle-detection-classification/` | _TBD_ | Not Started |
| 3 | Face Detection | Detect faces, match candidates against enrolled DB | Phase 4 | `modules/face-detection/` | _TBD_ | Not Started |
| 4 | ANPR | Read plates, cross-check registered list | Phase 4 | `modules/anpr/` | _TBD_ | Not Started |
| 5 | Virtual Fence Intrusion Detection | Geofence lifecycle + crossing detection | Phase 5 | `modules/virtual-fence-intrusion-detection/` | _TBD_ | Not Started |
| 6 | Suspicious Activity Detection | Composite behavioral rules engine | Phase 5 | `modules/suspicious-activity-detection/` | _TBD_ | Not Started |
| 7 | Night-Time Movement Detection | Low-light/IR detection support | Phase 5 & 7 | `modules/night-time-movement-detection/` | _TBD_ | Not Started |
| 8 | Real-Time Alert Generation & Event Logging | Aggregate, dedup, alert, audit-log | Phase 6 | `modules/real-time-alert-generation-event-logging/` | _TBD_ | Not Started |

**Status** and **Owner** are tracked in the header of each module's own `PRD.md` — this
table is a rollup. Update both places when either changes.

---

## 5. Repository Structure

```
ibvap/
├── modules/                        # ← one folder per capability module (this task)
│   ├── human-detection-tracking/
│   │   ├── ARCHITECTURE.md
│   │   ├── PHASES.md
│   │   ├── RULES.md
│   │   ├── PRD.md
│   │   └── DESIGN.md
│   ├── vehicle-detection-classification/  (same 5-file structure)
│   ├── face-detection/                    (same 5-file structure)
│   ├── anpr/                              (same 5-file structure)
│   ├── virtual-fence-intrusion-detection/ (same 5-file structure)
│   ├── suspicious-activity-detection/     (same 5-file structure)
│   ├── night-time-movement-detection/     (same 5-file structure)
│   ├── real-time-alert-generation-event-logging/ (same 5-file structure)
│   ├── _shared/
│   │   └── CONTRACTS.md            # cross-module event/interface definitions — lead-edited only
│   └── _archive/
│       └── README.md               # snapshot-before-overwrite convention, see WORKFLOW.md
│
├── edge/                          # Runs at BOP, close to cameras
│   ├── ingestion/                 # shared — see §3
│   ├── inference/
│   │   ├── detector/              # owned by Modules 1 & 2 (shared instance, different classes)
│   │   ├── tracker/               # owned by Modules 1 & 2 (shared)
│   │   └── models/
│   ├── geofence_engine/           # owned by Module 5
│   └── local_buffer/              # shared — see §3
│
├── services/
│   ├── face_match_service/            # Module 3
│   ├── anpr_service/                  # Module 4
│   ├── vehicle_classifier_service/    # Module 2
│   ├── rules_alert_engine/            # Module 6
│   └── event_bus_adapters/            # Module 8
│
├── backend_api/
│   ├── app/
│   │   ├── auth/                  # shared
│   │   ├── geofence/               # Module 5
│   │   ├── enrollment/             # Module 3
│   │   ├── alerts/                 # Module 8
│   │   └── integrations/           # Module 8 (C2 connectors)
│   ├── migrations/
│   └── tests/
│
├── dashboard/                      # shared shell; UI ownership split per module's DESIGN.md
│   ├── src/
│   │   ├── components/
│   │   │   ├── map/                # Module 5
│   │   │   ├── alert_feed/         # Module 8
│   │   │   └── playback/           # shared
│   │   ├── pages/
│   │   └── lib/
│   └── public/
│
├── infra/                          # shared — see §3
├── ml/                             # shared training/eval infra; Module 7 uses ml/training/ for night-mode
├── docs/
│   ├── ARCHITECTURE.md             # this file
│   ├── PHASES.md
│   ├── RULES.md
│   ├── PRD.md
│   ├── PARAMETERS.md
│   └── design.md
│
├── WORKFLOW.md                     # how modules are built, reviewed, and merged (no Git)
│
└── tests/
```

---

## 6. How To Use This Structure

- Each module folder is **self-contained**: its `ARCHITECTURE.md`, `PHASES.md`,
  `RULES.md`, `PRD.md`, and `DESIGN.md` should give a teammate everything they need to
  start, without having to read the whole system's docs first — though every module
  file links back to the relevant root doc for full context.
- The **root docs** (`PHASES.md`, `RULES.md`, `PRD.md`, `PARAMETERS.md`, `design.md`)
  remain the shared system-wide reference — module docs pull relevant slices from them,
  not the other way around.
- To track project status: update the **Owner** and **Status** fields at the top of a
  module's `PRD.md` as work progresses, and mirror the change in the Module Index table
  above (§4).
- When a module's interface changes (its published event schema, its API contract), that
  change should be reflected in *both* the module's own `ARCHITECTURE.md` and any other
  module's docs that consume it — cross-module dependencies are called out explicitly in
  each module's `PHASES.md` under "Dependencies."
