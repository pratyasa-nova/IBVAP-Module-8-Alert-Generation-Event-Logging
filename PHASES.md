# IBVAP — Phased Delivery Plan

Seven phases, each with a working, demoable increment. Phases 2–4 form the MVP; 5–7 turn
the MVP into something a border security force could actually run.

---

## Phase 1 — Foundations, Requirements & Data Governance

**Goal:** Nail down what you're actually building before writing detection code.

- Camera/infrastructure audit: resolution, frame rate, RTSP/ONVIF support, night vision
  (IR/thermal) capability, network bandwidth at representative BOP sites.
- Define the enrolled-persons database schema and access-control model for face matching
  (who can enroll, who can view a match, retention period) — this needs to be settled
  before any face code is written, not after.
- Define initial geofence requirements with end users (how many zones per camera, what
  counts as an intrusion, day vs night thresholds).
- Define alert severity levels and required response SLA per severity.
- Stand up the monorepo skeleton, CI pipeline, and dev/staging environments.

**Exit criteria:** signed-off requirements doc, camera inventory, data-retention policy,
empty-but-running repo with CI green.

---

## Phase 2 — Video Ingestion & Streaming Pipeline

**Goal:** Get every camera's stream reliably into the system, nothing AI yet.

- RTSP/ONVIF ingestion via GStreamer/DeepStream, multi-stream handling.
- Camera health monitoring (stream up/down, frame-drop detection, auto-reconnect).
- Store-and-forward local buffer for links that drop out.
- Basic live-view in the dashboard (grid of camera tiles, no analytics overlay yet).

**Exit criteria:** all pilot cameras streaming reliably for 72 hours with automatic
recovery from at least one simulated network drop per camera.

---

## Phase 3 — Core Detection & Tracking

**Goal:** Human and vehicle detection with stable IDs, running in real time.

- Deploy YOLO26 (edge) for human/vehicle detection, benchmark FPS per camera on target
  hardware (Jetson Orin class).
- Integrate ByteTrack for multi-object tracking with persistent IDs.
- Vehicle classification (car/truck/two-wheeler/other) as either extra YOLO classes or a
  lightweight CNN head on crops.
- Live bounding-box + track-ID overlay in the dashboard.

**Exit criteria:** detection + tracking running live on all pilot cameras within target
FPS/latency budget, with a measured baseline precision/recall on a held-out test set.

---

## Phase 4 — Recognition: Face Match & ANPR

**Goal:** Turn "there's a person/vehicle" into "who/what is it."

- Face detection + embedding (InsightFace/ArcFace), enrollment workflow, similarity-search
  matching against the enrolled DB, confidence-threshold tuning.
- ANPR pipeline: plate detector → OCR → cross-check against registered-vehicle list.
- Unregistered-vehicle-crossing-geofence snapshot capture and flag.
- All matches logged with confidence score, model version, and reviewing operator field
  (initially null — no one has reviewed it yet).

**Exit criteria:** measured false-positive/false-negative rates for both face match and
ANPR on the pilot dataset, reviewed and accepted by end users as operationally usable.

---

## Phase 5 — Dynamic Geofencing & Behavioral Analytics

**Goal:** Turn detections into "this specific thing matters right now."

- Geofence data model in PostGIS: versioned polygons, zone type, severity, active
  schedule, approval workflow.
- Map-based draw/edit UI (Mapbox GL Draw/Leaflet.draw) for operators — create, resize,
  schedule, and retire zones without a redeploy.
- Pixel-space per-camera fences (v1) and geo-space multi-camera fences via homography
  calibration (v2, for cameras with overlapping coverage).
- Calibration drift detection: periodically re-check each camera's homography reference
  points and flag its geofences as "unverified" if the camera has moved, been tampered
  with, or reset (e.g. after a PTZ preset change) — rather than letting a stale fence
  keep enforcing silently.
- Rule-based suspicious-activity detection: loitering time thresholds, direction-against-
  flow, group-size anomalies, posture cues (climbing/crawling) via pose keypoints, plus
  kinematic (speed/path), vehicle, and multi-camera correlation signals combined into
  composite rules per zone — full parameter set and defaults in `PARAMETERS.md`.
- Night-time movement detection: low-light enhancement pre-processing or IR/thermal model
  path, tuned separately from the daytime pipeline.

**Exit criteria:** an operator can create/modify/retire a geofence entirely through the UI
and see it take effect at the edge within a defined time budget (e.g. under 10 seconds),
with no code change or restart. Suspicious-activity composite rules run in shadow mode
against pilot footage before going live for real alerting, per the field-tuning process
in `PARAMETERS.md` §10.

---

## Phase 6 — Alerting, Dashboard & Command Integration

**Goal:** Get the right alert to the right person fast, with evidence attached.

- Real-time alert engine consuming the event bus, applying severity + dedup logic
  (don't fire 40 alerts for one person walking through 3 camera fields).
- Alert feed UI with live map, snapshot/clip playback, and operator acknowledgment flow.
- Notification fan-out (dashboard push, SMS/radio dispatch adapter, C2 system API/webhook
  integration).
- Full event/audit log: every detection, match, alert, and operator action, queryable by
  time range and camera.

**Exit criteria:** end-to-end demo — an intrusion event at a pilot camera produces an
alert on the dashboard with snapshot evidence, and a mock C2 integration receives the
same event, within the target latency.

---

## Phase 7 — Hardening, Scaling & Field Deployment

**Goal:** Make it survive contact with an actual remote border post.

- Edge resource optimization (model quantization/INT8, batching, DLA offload where
  hardware supports it) to hit target FPS on modest Jetson hardware.
- Security hardening: mTLS between services, RBAC audit, penetration test pass, air-gapped
  deployment mode validated.
- Load/soak testing at realistic camera counts and network conditions (including
  degraded/intermittent links).
- Pilot deployment at 1–2 real BOP sites, structured feedback loop with end users.
- MLOps: retraining pipeline for models that underperform in field conditions (dust, fog,
  glare) using field-collected data, with a human review gate before any retrained model
  goes live.

**Exit criteria:** pilot sites running unattended for a defined soak period with alert
accuracy meeting the threshold agreed in Phase 1, and a documented process for future
model updates.
